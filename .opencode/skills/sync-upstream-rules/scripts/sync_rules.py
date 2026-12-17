#!/usr/bin/env python3
"""对比当前仓库规则与上游: 时间戳 + 内容 diff, 按需同步并保持 Surge 格式。"""

from __future__ import annotations

import argparse
import datetime as dt
import difflib
import re
import sys
import urllib.error
import urllib.request
from collections import Counter
from pathlib import Path


SURGE_RULE_RE = re.compile(
    r"^(DOMAIN|DOMAIN-SUFFIX|DOMAIN-KEYWORD|IP-CIDR|IP-CIDR6|IP-ASN|USER-AGENT|"
    r"PROCESS-NAME|URL-REGEX|OR),"
)
UPDATED_RE = re.compile(r"^#\s*UPDATED:\s*(.+?)\s*$", re.MULTILINE)
REPO_RE = re.compile(r"^#\s*REPO:\s*(\S+)\s*$", re.MULTILINE)


def find_repo_root() -> Path:
    current = Path(__file__).resolve().parent
    for parent in [current, *current.parents]:
        if (parent / ".git").exists() or (parent / "AGENTS.md").exists():
            return parent
    return Path.cwd()


def upstream_for(local_file: Path, raw: str) -> tuple[str | None, str | None]:
    """根据文件头部的 # REPO 推导上游 raw URL。"""
    repo_match = REPO_RE.search(raw)
    repo = repo_match.group(1) if repo_match else ""
    local_dir = local_file.parent.name
    local_name = local_file.name
    if "blackmatrix7/ios_rule_script" in repo:
        if local_dir == "Direct":
            path = "AdGuardSDNSFilter/Direct/Direct.list"
        else:
            path = f"{local_dir}/{local_name}"
        return (
            "blackmatrix7",
            f"https://raw.githubusercontent.com/blackmatrix7/ios_rule_script/master/rule/Surge/{path}",
        )
    if "erwanjun/surge-claude-rules" in repo:
        return (
            "erwanjun",
            f"https://raw.githubusercontent.com/erwanjun/surge-claude-rules/main/Surge/{local_name}",
        )
    if "alphal/ios_rule_script" in repo:
        return (None, "upstream repo alphal/ios_rule_script is private or missing (404)")
    if not repo:
        return (None, "manual list without # REPO")
    return (None, f"unsupported upstream repo: {repo}")


def fetch_text(url: str) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": "rules-skills"})
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return resp.read().decode("utf-8")
    except urllib.error.HTTPError as exc:
        raise RuntimeError(f"HTTP {exc.code}") from exc
    except Exception as exc:  # noqa: BLE001
        raise RuntimeError(str(exc)) from exc


def parse_updated(text: str) -> tuple[str | None, dt.datetime | None]:
    match = UPDATED_RE.search(text)
    if not match:
        return None, None
    value = match.group(1).strip()
    for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d"):
        try:
            return value, dt.datetime.strptime(value, fmt)
        except ValueError:
            continue
    try:
        return value, dt.datetime.fromisoformat(value.replace("Z", "+00:00")).replace(tzinfo=None)
    except ValueError:
        return value, None


def rule_lines(text: str) -> list[str]:
    return [line.strip() for line in text.splitlines() if line.strip() and not line.lstrip().startswith("#")]


def validate_surge(text: str) -> str | None:
    for lineno, line in enumerate(text.splitlines(), 1):
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if not SURGE_RULE_RE.match(stripped):
            return f"第 {lineno} 行不是已知 Surge 规则类型: {stripped[:80]}"
    return None


def summarize_diff(local_text: str, remote_text: str) -> dict:
    local_rules = rule_lines(local_text)
    remote_rules = rule_lines(remote_text)
    local_counter = Counter(local_rules)
    remote_counter = Counter(remote_rules)
    added = list((remote_counter - local_counter).elements())
    removed = list((local_counter - remote_counter).elements())
    local_meta = [line for line in local_text.splitlines() if line.lstrip().startswith("#")]
    remote_meta = [line for line in remote_text.splitlines() if line.lstrip().startswith("#")]
    return {
        "added": added,
        "removed": removed,
        "meta_changed": local_meta != remote_meta,
        "reordered": sorted(local_rules) == sorted(remote_rules) and local_rules != remote_rules,
    }


def print_diff(name: str, local_text: str, remote_text: str) -> None:
    diff = difflib.unified_diff(
        local_text.splitlines(),
        remote_text.splitlines(),
        fromfile=f"{name}(local)",
        tofile=f"{name}(upstream)",
        lineterm="",
    )
    for line in diff:
        print(f"    {line}")


def main() -> int:
    parser = argparse.ArgumentParser(description="对比并同步当前仓库规则与上游")
    parser.add_argument("--check", action="store_true", help="只检查不写入(默认行为)")
    parser.add_argument("--apply", action="store_true", help="写入可同步的规则文件")
    parser.add_argument("--all", action="store_true", help="选择全部当前规则(apply 时必须显式指定 --all 或 --rule)")
    parser.add_argument("--rule", action="append", default=[], help="按目录名/文件名选择规则, 可重复")
    parser.add_argument("--include-same-time", action="store_true", help="UPDATED 相同但内容有 diff 时也允许写入")
    parser.add_argument("--force", action="store_true", help="即使本地时间更新也强制写入上游")
    parser.add_argument("--diff", action="store_true", help="打印变更文件的 unified diff")
    parser.add_argument("--root", help="仓库根目录(默认自动探测)")
    args = parser.parse_args()
    if args.check and args.apply:
        parser.error("--check 与 --apply 不能同时使用")

    root = Path(args.root).resolve() if args.root else find_repo_root()
    all_files = sorted(root.glob("*/*.list"))
    if not all_files:
        print("ERROR: 未找到 */*.list 规则文件", file=sys.stderr)
        return 2

    selected_names = set(args.rule)
    if selected_names:
        files = [
            file for file in all_files
            if file.parent.name in selected_names
            or file.stem in selected_names
            or file.relative_to(root).as_posix() in selected_names
        ]
        missing = selected_names - {
            name for file in files
            for name in (file.parent.name, file.stem, file.relative_to(root).as_posix())
        }
        if missing:
            print(f"WARN: 未匹配到规则: {', '.join(sorted(missing))}", file=sys.stderr)
    else:
        files = all_files

    if args.apply and not args.all and not selected_names:
        print("ERROR: --apply 需要通过 --rule <Name> 或 --all 明确指定范围", file=sys.stderr)
        return 2

    status_counts: Counter[str] = Counter()
    written = []
    for file in files:
        rel = file.relative_to(root).as_posix()
        label = f"{file.parent.name}/{file.name}"
        local_text = file.read_text(encoding="utf-8")
        source, target = upstream_for(file, local_text)
        if not source:
            print(f"SKIP     {label}: {target}")
            status_counts["skipped"] += 1
            continue
        try:
            remote_text = fetch_text(target)
        except RuntimeError as exc:
            print(f"SKIP     {label}: 无法获取上游({exc}): {target}")
            status_counts["skipped"] += 1
            continue
        format_error = validate_surge(remote_text)
        if format_error:
            print(f"INVALID  {label}: 上游不是合法 Surge 格式, {format_error}")
            status_counts["invalid"] += 1
            continue

        local_updated_raw, local_updated = parse_updated(local_text)
        remote_updated_raw, remote_updated = parse_updated(remote_text)
        local_str = local_updated_raw or "-"
        remote_str = remote_updated_raw or "-"
        same_content = local_text == remote_text

        if same_content:
            status = "same"
            diff_info = None
        elif remote_updated and local_updated and remote_updated > local_updated:
            status = "upstream_newer"
            diff_info = summarize_diff(local_text, remote_text)
        elif remote_updated and local_updated and remote_updated < local_updated:
            status = "local_newer"
            diff_info = summarize_diff(local_text, remote_text)
        else:
            status = "same_time_diff"
            diff_info = summarize_diff(local_text, remote_text)

        extra = ""
        if diff_info:
            parts = []
            if diff_info["added"]:
                parts.append(f"+{len(diff_info['added'])}")
            if diff_info["removed"]:
                parts.append(f"-{len(diff_info['removed'])}")
            if diff_info["reordered"]:
                parts.append("reordered")
            if diff_info["meta_changed"]:
                parts.append("header_changed")
            extra = " " + " ".join(parts) if parts else " header_only"
        print(f"{status:<14} {label}: UPDATED {local_str} -> {remote_str}{extra}")
        status_counts[status] += 1

        allow_write = False
        if args.apply:
            if status == "upstream_newer":
                allow_write = True
            elif status == "same_time_diff" and args.include_same_time:
                allow_write = True
            elif args.force:
                allow_write = True
        if allow_write:
            file.write_text(remote_text, encoding="utf-8")
            written.append(label)
            print(f"  -> 已写入 {rel}")
        elif args.diff and diff_info is not None:
            print_diff(label, local_text, remote_text)

    print("汇总: " + ", ".join(f"{key}={value}" for key, value in sorted(status_counts.items())))
    if written:
        print(f"已更新 {len(written)} 个文件: {', '.join(written)}")
    if args.apply and not written:
        print("没有写入任何文件")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
