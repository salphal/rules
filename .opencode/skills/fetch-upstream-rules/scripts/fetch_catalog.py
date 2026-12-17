#!/usr/bin/env python3
"""抓取各上游仓库的规则集名称与来源, 输出到仓库根目录 upstream-rules.json。"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path


SOURCES = {
    "blackmatrix7": {
        "repo": "blackmatrix7/ios_rule_script",
        "ref": "master",
        "format": "surge",
        "syncable": True,
        "homepage": "https://github.com/blackmatrix7/ios_rule_script",
    },
    "erwanjun": {
        "repo": "erwanjun/surge-claude-rules",
        "ref": "main",
        "format": "surge",
        "syncable": True,
        "homepage": "https://github.com/erwanjun/surge-claude-rules",
    },
    "loyalsoldier-clash": {
        "repo": "Loyalsoldier/clash-rules",
        "ref": "release",
        "format": "clash-rule-provider",
        "syncable": False,
        "homepage": "https://github.com/Loyalsoldier/clash-rules",
    },
    "loyalsoldier-v2ray": {
        "repo": "Loyalsoldier/v2ray-rules-dat",
        "ref": "latest-release",
        "format": "v2ray-rules-dat-text",
        "syncable": False,
        "homepage": "https://github.com/Loyalsoldier/v2ray-rules-dat",
    },
    "metacubex": {
        "repo": "MetaCubeX/meta-rules-dat",
        "ref": "meta",
        "format": "meta-rules-list",
        "syncable": False,
        "homepage": "https://github.com/MetaCubeX/meta-rules-dat",
    },
    "v2fly-domain-list": {
        "repo": "v2fly/domain-list-community",
        "ref": "master",
        "format": "v2fly-domain-list",
        "syncable": False,
        "homepage": "https://github.com/v2fly/domain-list-community",
    },
}


def http_json(url: str) -> object:
    headers = {
        "User-Agent": "rules-skills",
        "Accept": "application/vnd.github+json",
    }
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    last_error: Exception | None = None
    for attempt in range(3):
        req = urllib.request.Request(url, headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                return json.load(resp)
        except urllib.error.HTTPError as exc:
            body = exc.read().decode("utf-8", errors="replace")[:200]
            if exc.code < 500 and exc.code != 429:
                raise RuntimeError(f"HTTP {exc.code}: {body}") from exc
            last_error = RuntimeError(f"HTTP {exc.code}: {body}")
        except Exception as exc:  # noqa: BLE001 - 网络超时/抖动重试
            last_error = exc
        if attempt < 2:
            time.sleep(2 * (attempt + 1))
    raise RuntimeError(str(last_error))


def github_tree(repo: str, ref: str) -> list[dict]:
    url = f"https://api.github.com/repos/{repo}/git/trees/{ref}?recursive=1"
    data = http_json(url)
    if not isinstance(data, dict) or "tree" not in data:
        raise RuntimeError(f"unexpected GitHub tree response: {str(data)[:200]}")
    if data.get("truncated"):
        print(f"WARN: GitHub tree truncated for {repo}@{ref}", file=sys.stderr)
    return data["tree"]


def raw_github(repo: str, ref: str, path: str) -> str:
    return f"https://raw.githubusercontent.com/{repo}/{ref}/{path}"


def local_upstream_path(local_dir: str, local_name: str, raw: str) -> tuple[str, str] | None:
    """返回本地文件对应的 (source_id, upstream_path)。"""
    repo_match = None
    for line in raw.splitlines()[:12]:
        if line.startswith("# REPO:"):
            repo_match = line.split(":", 1)[1].strip()
            break
    if not repo_match:
        return None
    if "blackmatrix7/ios_rule_script" in repo_match:
        if local_dir == "Direct":
            return "blackmatrix7", "rule/Surge/AdGuardSDNSFilter/Direct/Direct.list"
        return "blackmatrix7", f"rule/Surge/{local_dir}/{local_name}"
    if "erwanjun/surge-claude-rules" in repo_match:
        return "erwanjun", f"Surge/{local_name}"
    return None


def build_local_map(root: Path) -> dict[tuple[str, str], str]:
    result = {}
    for file in sorted(root.glob("*/*.list")):
        rel = file.relative_to(root).as_posix()
        local_dir = file.parent.name
        local_name = file.name
        raw = file.read_text(encoding="utf-8")
        mapped = local_upstream_path(local_dir, local_name, raw)
        if mapped:
            result[mapped] = rel
    return result


def fetch_blackmatrix7() -> list[dict]:
    repo = SOURCES["blackmatrix7"]["repo"]
    ref = SOURCES["blackmatrix7"]["ref"]
    rules = []
    for item in github_tree(repo, ref):
        path = item.get("path", "")
        if item.get("type") != "blob" or not path.startswith("rule/Surge/") or not path.endswith(".list"):
            continue
        name = path.rsplit("/", 1)[-1][:-5]
        rules.append({
            "name": name,
            "source": "blackmatrix7",
            "format": "surge",
            "path": path,
            "url": raw_github(repo, ref, path),
            "syncable": True,
        })
    return rules


def fetch_erwanjun() -> list[dict]:
    repo = SOURCES["erwanjun"]["repo"]
    ref = SOURCES["erwanjun"]["ref"]
    rules = []
    for item in github_tree(repo, ref):
        path = item.get("path", "")
        if item.get("type") != "blob" or not path.startswith("Surge/") or not path.endswith(".list"):
            continue
        name = path.rsplit("/", 1)[-1][:-5]
        rules.append({
            "name": name,
            "source": "erwanjun",
            "format": "surge",
            "path": path,
            "url": raw_github(repo, ref, path),
            "syncable": True,
        })
    return rules


def fetch_loyalsoldier_clash() -> list[dict]:
    repo = SOURCES["loyalsoldier-clash"]["repo"]
    ref = SOURCES["loyalsoldier-clash"]["ref"]
    rules = []
    for item in github_tree(repo, ref):
        path = item.get("path", "")
        if item.get("type") != "blob" or "/" in path or not path.endswith(".txt"):
            continue
        name = path[:-4]
        rules.append({
            "name": name,
            "source": "loyalsoldier-clash",
            "format": "clash-rule-provider",
            "path": path,
            "url": raw_github(repo, ref, path),
            "syncable": False,
        })
    return rules


def fetch_loyalsoldier_v2ray() -> list[dict]:
    repo = SOURCES["loyalsoldier-v2ray"]["repo"]
    data = http_json(f"https://api.github.com/repos/{repo}/releases/latest")
    if not isinstance(data, dict):
        raise RuntimeError("unexpected latest release response")
    rules = []
    for asset in data.get("assets", []):
        filename = asset.get("name", "")
        if not filename.endswith(".txt"):
            continue
        name = filename[:-4]
        rules.append({
            "name": name,
            "source": "loyalsoldier-v2ray",
            "format": "v2ray-rules-dat-text",
            "path": filename,
            "url": asset.get("browser_download_url", ""),
            "syncable": False,
        })
    return rules


def fetch_metacubex() -> list[dict]:
    repo = SOURCES["metacubex"]["repo"]
    ref = SOURCES["metacubex"]["ref"]
    geo_entries = http_json(f"https://api.github.com/repos/{repo}/contents/geo?ref={ref}")
    if not isinstance(geo_entries, list):
        raise RuntimeError("unexpected contents response for geo/")
    rules = []
    for entry in geo_entries:
        kind = entry.get("name")
        if kind not in ("geosite", "geoip"):
            continue
        tree = http_json(f"https://api.github.com/repos/{repo}/git/trees/{entry['sha']}")
        for item in tree.get("tree", []):
            path = item.get("path", "")
            if item.get("type") != "blob" or not path.endswith(".list"):
                continue
            name = path[:-5]
            rules.append({
                "name": name,
                "source": "metacubex",
                "format": "meta-rules-list",
                "path": f"geo/{kind}/{path}",
                "url": raw_github(repo, ref, f"geo/{kind}/{path}"),
                "syncable": False,
                "category": kind,
            })
    return rules


def fetch_v2fly() -> list[dict]:
    repo = SOURCES["v2fly-domain-list"]["repo"]
    ref = SOURCES["v2fly-domain-list"]["ref"]
    rules = []
    for item in github_tree(repo, ref):
        path = item.get("path", "")
        if item.get("type") != "blob" or not path.startswith("data/") or "/" in path[len("data/"):]:
            continue
        name = path[len("data/"):]
        rules.append({
            "name": name,
            "source": "v2fly-domain-list",
            "format": "v2fly-domain-list",
            "path": path,
            "url": raw_github(repo, ref, path),
            "syncable": False,
        })
    return rules


FETCHERS = {
    "blackmatrix7": fetch_blackmatrix7,
    "erwanjun": fetch_erwanjun,
    "loyalsoldier-clash": fetch_loyalsoldier_clash,
    "loyalsoldier-v2ray": fetch_loyalsoldier_v2ray,
    "metacubex": fetch_metacubex,
    "v2fly-domain-list": fetch_v2fly,
}


def main() -> int:
    parser = argparse.ArgumentParser(description="抓取上游规则集目录并写入本地 JSON")
    parser.add_argument("--output", default="upstream-rules.json", help="输出文件(默认 upstream-rules.json)")
    parser.add_argument("--source", action="append", choices=sorted(SOURCES), help="只抓取指定来源, 可重复")
    args = parser.parse_args()

    root = Path.cwd()
    output = Path(args.output)
    if not output.is_absolute():
        output = root / output
    local_map = build_local_map(root)
    selected_sources = args.source or list(SOURCES)

    sources_meta = {}
    rules = []
    errors = []
    for source_id in selected_sources:
        meta = dict(SOURCES[source_id])
        try:
            fetched = FETCHERS[source_id]()
        except Exception as exc:  # noqa: BLE001 - 记录单个来源失败, 不中断其他来源
            errors.append(f"{source_id}: {exc}")
            meta["count"] = 0
            meta["error"] = str(exc)
            sources_meta[source_id] = meta
            continue
        for rule in fetched:
            key = (source_id, rule["path"])
            local_path = local_map.get(key)
            if local_path:
                rule["local_path"] = local_path
            rules.append(rule)
        meta["count"] = len(fetched)
        sources_meta[source_id] = meta

    rules.sort(key=lambda item: (item["source"], item["name"], item["path"]))
    catalog = {
        "generated_at": dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat(),
        "sources": sources_meta,
        "rules": rules,
    }
    output.write_text(json.dumps(catalog, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(f"已写入 {output}")
    for source_id in selected_sources:
        meta = sources_meta[source_id]
        suffix = " (ERROR)" if meta.get("error") else ""
        print(f"  {source_id}: {meta.get('count', 0)}{suffix}")
    local_matched = sum(1 for rule in rules if rule.get("local_path"))
    print(f"共 {len(rules)} 条规则名, 其中 {local_matched} 条匹配当前仓库文件")
    if errors:
        for err in errors:
            print(f"ERROR: {err}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
