"""
search_ai_baseline.py — AI search visibility baseline storage and retrieval.

Stores and compares Share of AI Voice (SAV) baselines for /seo search-ai
baseline and track commands. Data lives in ~/.config/claude-seo/ai-search-baseline.json.

Usage:
    python search_ai_baseline.py save   --url URL --data JSON_STRING
    python search_ai_baseline.py load   --url URL
    python search_ai_baseline.py list
    python search_ai_baseline.py delete --url URL
    python search_ai_baseline.py diff   --url URL --data JSON_STRING

All commands output JSON.
"""

import argparse
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path


CONFIG_DIR = Path.home() / ".config" / "claude-seo"
BASELINE_FILE = CONFIG_DIR / "ai-search-baseline.json"


def _load_store() -> dict:
    if not BASELINE_FILE.exists():
        return {}
    try:
        return json.loads(BASELINE_FILE.read_text())
    except (json.JSONDecodeError, OSError):
        return {}


def _save_store(store: dict) -> None:
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    BASELINE_FILE.write_text(json.dumps(store, indent=2))


def _normalise_url(url: str) -> str:
    """Strip trailing slash for consistent keying."""
    return url.rstrip("/")


def cmd_save(url: str, data: dict) -> dict:
    store = _load_store()
    key = _normalise_url(url)
    data["url"] = key
    data["captured_at"] = datetime.now(timezone.utc).isoformat()
    store[key] = data
    _save_store(store)
    return {"status": "saved", "url": key, "captured_at": data["captured_at"]}


def cmd_load(url: str) -> dict:
    store = _load_store()
    key = _normalise_url(url)
    baseline = store.get(key)
    if baseline is None:
        return {"status": "not_found", "url": key}
    return {"status": "found", "baseline": baseline}


def cmd_list() -> dict:
    store = _load_store()
    entries = [
        {
            "url": v.get("url", k),
            "captured_at": v.get("captured_at"),
            "overall_score": v.get("overall_score"),
            "sav_percent": v.get("sav_percent"),
        }
        for k, v in store.items()
    ]
    return {"status": "ok", "count": len(entries), "baselines": entries}


def cmd_delete(url: str) -> dict:
    store = _load_store()
    key = _normalise_url(url)
    if key not in store:
        return {"status": "not_found", "url": key}
    del store[key]
    _save_store(store)
    return {"status": "deleted", "url": key}


def cmd_diff(url: str, current: dict) -> dict:
    """Compare current SAV data against stored baseline and return deltas."""
    result = cmd_load(url)
    if result["status"] == "not_found":
        return {"status": "no_baseline", "url": _normalise_url(url),
                "message": "No baseline stored. Run `baseline` first."}

    baseline = result["baseline"]
    delta_score = (current.get("overall_score", 0) or 0) - (baseline.get("overall_score", 0) or 0)
    delta_sav = (current.get("sav_percent", 0) or 0) - (baseline.get("sav_percent", 0) or 0)

    platform_deltas = {}
    b_platforms = baseline.get("platform_scores", {})
    c_platforms = current.get("platform_scores", {})
    for platform in set(list(b_platforms.keys()) + list(c_platforms.keys())):
        b_val = b_platforms.get(platform, 0) or 0
        c_val = c_platforms.get(platform, 0) or 0
        platform_deltas[platform] = {
            "baseline": b_val,
            "current": c_val,
            "delta": c_val - b_val,
            "trend": "up" if c_val > b_val else ("down" if c_val < b_val else "flat"),
        }

    query_changes = []
    b_queries = {q.get("query"): q for q in baseline.get("query_results", [])}
    c_queries = {q.get("query"): q for q in current.get("query_results", [])}
    for query in set(list(b_queries.keys()) + list(c_queries.keys())):
        b_q = b_queries.get(query, {})
        c_q = c_queries.get(query, {})
        b_score = b_q.get("score", 0) or 0
        c_score = c_q.get("score", 0) or 0
        if b_score != c_score:
            query_changes.append({
                "query": query,
                "baseline_score": b_score,
                "current_score": c_score,
                "delta": c_score - b_score,
            })

    return {
        "status": "ok",
        "url": _normalise_url(url),
        "baseline_captured_at": baseline.get("captured_at"),
        "compared_at": datetime.now(timezone.utc).isoformat(),
        "overall": {
            "baseline_score": baseline.get("overall_score"),
            "current_score": current.get("overall_score"),
            "delta_score": delta_score,
            "baseline_sav": baseline.get("sav_percent"),
            "current_sav": current.get("sav_percent"),
            "delta_sav": round(delta_sav, 1),
        },
        "platform_deltas": platform_deltas,
        "query_changes": sorted(query_changes, key=lambda x: abs(x["delta"]), reverse=True),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="AI search visibility baseline manager")
    sub = parser.add_subparsers(dest="command", required=True)

    p_save = sub.add_parser("save", help="Store a new baseline")
    p_save.add_argument("--url", required=True)
    p_save.add_argument("--data", required=True, help="JSON string with SAV results")

    p_load = sub.add_parser("load", help="Load stored baseline for a URL")
    p_load.add_argument("--url", required=True)

    sub.add_parser("list", help="List all stored baselines")

    p_del = sub.add_parser("delete", help="Delete a stored baseline")
    p_del.add_argument("--url", required=True)

    p_diff = sub.add_parser("diff", help="Compare current results vs stored baseline")
    p_diff.add_argument("--url", required=True)
    p_diff.add_argument("--data", required=True, help="JSON string with current SAV results")

    args = parser.parse_args()

    if args.command == "save":
        try:
            data = json.loads(args.data)
        except json.JSONDecodeError as e:
            print(json.dumps({"status": "error", "message": f"Invalid JSON: {e}"}))
            sys.exit(1)
        print(json.dumps(cmd_save(args.url, data)))

    elif args.command == "load":
        print(json.dumps(cmd_load(args.url)))

    elif args.command == "list":
        print(json.dumps(cmd_list()))

    elif args.command == "delete":
        print(json.dumps(cmd_delete(args.url)))

    elif args.command == "diff":
        try:
            data = json.loads(args.data)
        except json.JSONDecodeError as e:
            print(json.dumps({"status": "error", "message": f"Invalid JSON: {e}"}))
            sys.exit(1)
        print(json.dumps(cmd_diff(args.url, data)))


if __name__ == "__main__":
    main()
