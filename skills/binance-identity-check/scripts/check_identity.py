#!/usr/bin/env python3
import argparse
import json
import re
import unicodedata
from typing import Dict, List, Optional, Tuple

ROSTER = {
    "tg": {
        "Admin": ["bifrost_monochrome", "zhaohong88", "melekbinance", "flugdreka", "binanciera", "kerrbox", "rbcccc", "ribka7", "symbiotic_bnbangel", "amit_xu", "heyibinance", "binance_bibi_apac", "christina_binance"],
        "Binance Angel": ["amanbinance", "toni_bnb", "dilipbinance", "naralion", "catlovers4", "racnuta_bnb", "sayedbinance", "wh1shmast3r", "bnb_angel", "regulus18", "jerome_bnb", "angelbpt", "quakebnb", "aminukano", "gajender_bnb"],
        "Binance Associate": ["sunshinebinance", "aminabinance", "amandabinance", "hamybinance", "milabnb", "dianabnb"],
        "Bot": ["binance_price_prediction_bot", "binancecryptoanalysisbot", "bquerry_bot", "binanceinfocontentbot", "binanceofficialcopytradingbot", "b_query_bot", "communitysentinelbot", "binance_activities_bot", "binance_glados_bot", "binanceannouncementschannelbot", "hal9000cgbot"],
    },
    "x": {
        "Affiliated Accounts": ["binance", "binanceacademy", "binanceresearch", "binancehelpdesk", "binanceafrica", "binanceangels", "binance_aus", "binancebrasil", "binancearabic", "binancearg", "binancepk", "binance_vietnam", "binanceafrique", "binanceukraine", "binancewallet", "binancefutures", "binancezh", "binance_intern", "binancevip", "binancedesi", "binanceitalian", "lebinancefr", "cis_binance", "binancees", "binance_nzl", "_binancejapan", "binancemoonbix", "binancepoland", "binanceforin", "yzilabs", "bnbchain"],
    },
    "discord": {
        "Binance Angel": ["whizikem", "skysnake2005", "rvs1337", "lynley", "wisdomalmighty", "abjr21bnb", "kryptoniankh", "abdourahmanj", "unrealbnb", "ace1312_"],
        "Binance Team": ["nyny__04", "moebius_one", "cvwonder.", "binancehelpdesk_0871", "satoshisgf", "angleeas", "crypto2vibe"],
        "Admin": ["satoshisgf", "angleeas", "crypto2vibe"],
        "Binance Associate": ["hamybinance", "dianabinance", "sunshinebinance"],
    },
    "team": {
        "Leadership / Executive": ["heyibinance", "_richardteng", "cz_binance"],
    },
}
TEAM_NOTES = {
    "heyibinance": "Co-Founder & Chief Customer Service Officer",
    "_richardteng": "CEO",
    "cz_binance": "Founder, Former CEO",
}
PLATFORMS = ["tg", "x", "discord", "team"]
LOOKALIKES = str.maketrans({
    '0': 'o', '1': 'l', '3': 'e', '5': 's', '7': 't',
    'а': 'a', 'е': 'e', 'о': 'o', 'р': 'p', 'с': 'c', 'і': 'i', 'ј': 'j', 'х': 'x', 'у': 'y', 'к': 'k', 'в': 'b', 'м': 'm', 'н': 'h', 'т': 't'
})


def normalize_username(value: str) -> str:
    v = value.strip()
    if v.startswith('@'):
        v = v[1:]
    return v.lower()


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
