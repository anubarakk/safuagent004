#!/usr/bin/env python3
import argparse
import json
import re
import unicodedata
from pathlib import Path
from typing import Dict, List, Optional, Tuple

SCRIPT_DIR = Path(__file__).resolve().parent
SKILL_DIR = SCRIPT_DIR.parent
ROSTER_PATH = SKILL_DIR / "references" / "trusted-roster.md"

PLATFORMS = ["tg", "x", "discord", "team"]
PLATFORM_HEADINGS = {
    "TG": "tg",
    "X": "x",
    "Discord": "discord",
    "Binance Team": "team",
}
LOOKALIKES = str.maketrans({
    '0': 'o', '1': 'l', '3': 'e', '5': 's', '7': 't',
    'а': 'a', 'е': 'e', 'о': 'o', 'р': 'p', 'с': 'c', 'і': 'i', 'ј': 'j', 'х': 'x', 'у': 'y', 'к': 'k', 'в': 'b', 'м': 'm', 'н': 'h', 'т': 't'
})


def normalize_username(value: str) -> str:
    v = value.strip()
    if v.startswith('@'):
        v = v[1:]
    return v.lower()


def parse_roster() -> Tuple[Dict[str, Dict[str, List[str]]], Dict[str, str]]:
    roster: Dict[str, Dict[str, List[str]]] = {platform: {} for platform in PLATFORMS}
    team_notes: Dict[str, str] = {}
    current_platform: Optional[str] = None
    current_role: Optional[str] = None

    text = ROSTER_PATH.read_text(encoding="utf-8")
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line:
            continue

        if line.startswith("## "):
            heading = line[3:].strip()
            current_platform = PLATFORM_HEADINGS.get(heading)
            current_role = None
            continue

        if line.startswith("### "):
            current_role = line[4:].strip()
            if current_platform and current_role not in roster[current_platform]:
                roster[current_platform][current_role] = []
            continue

        if line.startswith("- ") and current_platform and current_role:
            item = line[2:].strip()
            username_part, sep, notes_part = item.partition(" — ")
            username = normalize_username(username_part)
            if not username:
                continue
            roster[current_platform].setdefault(current_role, []).append(username)
            if current_platform == "team" and sep and notes_part.strip():
                team_notes[username] = notes_part.strip()

    return roster, team_notes


ROSTER, TEAM_NOTES = parse_roster()


def skeleton(value: str) -> str:
    v = normalize_username(value)
    v = unicodedata.normalize('NFKC', v)
    v = v.translate(LOOKALIKES)
    return v


def levenshtein(a: str, b: str) -> int:
    if a == b:
        return 0
    if not a:
        return len(b)
    if not b:
        return len(a)
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        curr = [i]
        for j, cb in enumerate(b, 1):
            ins = curr[j - 1] + 1
            dele = prev[j] + 1
            sub = prev[j - 1] + (ca != cb)
            curr.append(min(ins, dele, sub))
        prev = curr
    return prev[-1]


def find_exact(user: str, platform: Optional[str] = None) -> List[Dict[str, str]]:
    hits = []
    targets = [platform] if platform else PLATFORMS
    for plat in targets:
        for role, users in ROSTER.get(plat, {}).items():
            if user in users:
                hit = {"platform": plat, "role": role, "username": user}
                if plat == 'team' and user in TEAM_NOTES:
                    hit['notes'] = TEAM_NOTES[user]
                hits.append(hit)
    return hits


def find_similar(user: str, platform: Optional[str] = None) -> Optional[Dict[str, str]]:
    targets = [platform] if platform else PLATFORMS
    us = skeleton(user)
    best = None
    for plat in targets:
        for role, users in ROSTER.get(plat, {}).items():
            for cand in users:
                if cand == user:
                    continue
                cs = skeleton(cand)
                if us == cs or levenshtein(us, cs) == 1:
                    return {"platform": plat, "role": role, "username": cand}
                dist = levenshtein(user, cand)
                if dist == 1 and best is None:
                    best = {"platform": plat, "role": role, "username": cand}
    return best


def analyze(username: str, platform: Optional[str] = None) -> Dict[str, object]:
    user = normalize_username(username)
    if platform:
        platform = platform.lower()
    exact = find_exact(user, platform)
    if exact:
        return {
            "input": username,
            "normalized": user,
            "platform": platform,
            "status": "Trusted roster match",
            "matches": exact,
        }
    cross = []
    if platform:
        cross = find_exact(user, None)
        cross = [x for x in cross if x['platform'] != platform]
    similar = find_similar(user, platform)
    if similar:
        return {
            "input": username,
            "normalized": user,
            "platform": platform,
            "status": "Possible impersonator",
            "similar_to": similar,
        }
    if cross:
        return {
            "input": username,
            "normalized": user,
            "platform": platform,
            "status": "Cross-platform mismatch",
            "matches": cross,
        }
    return {
        "input": username,
        "normalized": user,
        "platform": platform,
        "status": "No trusted roster match",
    }


def display_platform(p: Optional[str]) -> str:
    return {"tg": "TG", "x": "X", "discord": "Discord", "team": "Binance Team", None: "Unknown"}.get(p, str(p))


def print_human(r: Dict[str, object]) -> None:
    platform = display_platform(r.get('platform'))
    print("🛡️ Identity Verification")
    print()
    print(f"👤 Username: @{r['normalized']}")
    print(f"🌐 Platform: {platform}")
    role = "Unknown"
    status = r['status']
    if status == 'Trusted roster match':
        role = ", ".join(sorted({m['role'] for m in r['matches']}))
    elif status == 'Cross-platform mismatch':
        role = "Unknown"
    elif status == 'Possible impersonator':
        role = "Unknown"
    print(f"🏷️ Role: {role}")
    print()
    if status == 'Trusted roster match':
        print("✅ Trusted roster match")
        notes = [m.get('notes') for m in r['matches'] if m.get('notes')]
        if notes:
            print(f"ℹ️ Notes: {notes[0]}")
        print()
        print("⚠️ Still verify behavior if the person asks for anything sensitive.")
        print()
        print("**Next**")
        print("🛡️ Send the message too if you want a scam-behavior check.")
    elif status == 'Possible impersonator':
        s = r['similar_to']
        print("🚨 Possible impersonator")
        print()
        print(f"⚠️ This username looks similar to trusted user @{s['username']}, but it is **not** an exact match.")
        print()
        print("**Next**")
        print("🛡️ Do not trust it from appearance alone. Verify in the official public group and send me the message if you want a scam-behavior check too.")
    elif status == 'Cross-platform mismatch':
        m = r['matches'][0]
        print("❌ No trusted roster match")
        print()
        print(f"⚠️ This username exists in the trusted roster on {display_platform(m['platform'])}, not on {platform}.")
        print()
        print("**Next**")
        print("🛡️ Don’t assume the same username is trusted across platforms unless the roster confirms it.")
    else:
        print("❌ No trusted roster match")
        print()
        print("⚠️ Do not trust role claims without public verification.")
        print()
        print("**Next**")
        print("🛡️ If they claim to be support/admin/angel/team, verify through the official public channel — not DM.")


def main() -> int:
    ap = argparse.ArgumentParser(description='Check a Binance-related username against the trusted roster.')
    ap.add_argument('username')
    ap.add_argument('--platform', choices=PLATFORMS)
    ap.add_argument('--json', action='store_true')
    args = ap.parse_args()
    result = analyze(args.username, args.platform)
    if args.json:
        print(json.dumps(result, indent=2, sort_keys=True))
    else:
        print_human(result)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
