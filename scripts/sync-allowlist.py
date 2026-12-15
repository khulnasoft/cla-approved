#!/usr/bin/env python3
"""Sync pre-approved bot allowlist into a self-hosted CLA Assistant MongoDB.

This updates `allowListPattern` on Repo/Org documents so CLA checks treat the
listed bot accounts as allowlisted (no CLA signature required).

Usage:
  MONGODB_URI="mongodb://..." python3 scripts/sync-allowlist.py --org khulnasoft
  MONGODB_URI="mongodb://..." python3 scripts/sync-allowlist.py --repo owner/name

Options:
  --org <login>     Update an Org document (repeatable)
  --repo <owner/repo> Update a Repo document (repeatable)
  --dry-run         Print the computed allowlist without writing
  --bots-file       Path to cla-approved-bots.json (default: ./cla-approved-bots.json)

Notes:
  - Requires `pymongo` (pip install pymongo).
  - The script merges bot names into the existing allowListPattern, preserving
    any existing non-bot entries.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path


def load_bots(path: Path) -> list[str]:
    data = json.loads(path.read_text())
    bots = []
    for item in data.get("bots", []):
        name = (item.get("name") or "").strip()
        if name:
            bots.append(name)
    # de-dupe, preserve order
    seen = set()
    out = []
    for b in bots:
        if b.lower() not in seen:
            seen.add(b.lower())
            out.append(b)
    return out


def merge_allowlist(existing: str | None, bots: list[str]) -> str:
    items = [p.strip() for p in (existing or "").split(",") if p.strip()]
    seen = {p.lower() for p in items}
    for b in bots:
        if b.lower() not in seen:
            items.append(b)
            seen.add(b.lower())
    return ",".join(items)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--org", action="append", default=[])
    ap.add_argument("--repo", action="append", default=[])
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--bots-file", default="cla-approved-bots.json")
    args = ap.parse_args()

    bots = load_bots(Path(args.bots_file))
    if not bots:
        print("No bots found", file=sys.stderr)
        return 2

    if not args.org and not args.repo:
        print("Nothing to update. Pass --org and/or --repo.", file=sys.stderr)
        print("Computed allowlist:", ",".join(bots))
        return 2

    uri = os.environ.get("MONGODB_URI") or os.environ.get("MONGODB")
    if not uri:
        print("MONGODB_URI (or MONGODB) env var is required", file=sys.stderr)
        return 2

    try:
        from pymongo import MongoClient  # type: ignore
    except Exception as e:
        print("pymongo is required: pip install pymongo", file=sys.stderr)
        print(str(e), file=sys.stderr)
        return 2

    client = MongoClient(uri)
    db = client.get_default_database()
    if db is None:
        # fallback for URIs without db name
        db = client["cla_assistant"]

    updated = 0
    for org in args.org:
        doc = db.orgs.find_one({"org": org})
        if not doc:
            print(f"Org not found: {org}", file=sys.stderr)
            continue
        new_value = merge_allowlist(doc.get("allowListPattern"), bots)
        print(f"org {org}: {new_value}")
        if not args.dry_run:
            db.orgs.update_one({"_id": doc["_id"]}, {"$set": {"allowListPattern": new_value}})
            updated += 1

    for repo in args.repo:
        if "/" not in repo:
            print(f"Invalid repo (expected owner/name): {repo}", file=sys.stderr)
            continue
        owner, name = repo.split("/", 1)
        doc = db.repos.find_one({"owner": owner, "repo": name})
        if not doc:
            print(f"Repo not found: {owner}/{name}", file=sys.stderr)
            continue
        new_value = merge_allowlist(doc.get("allowListPattern"), bots)
        print(f"repo {owner}/{name}: {new_value}")
        if not args.dry_run:
            db.repos.update_one({"_id": doc["_id"]}, {"$set": {"allowListPattern": new_value}})
            updated += 1

    print(f"Done. Updated {updated} document(s).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
