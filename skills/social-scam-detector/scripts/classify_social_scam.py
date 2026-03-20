#!/usr/bin/env python3
import argparse
import json
from typing import Dict, List

RULES = {
    "fake-support": ["support", "help desk", "admin", "moderator", "mod", "staff", "technical team"],
    "impersonator": ["angel", "official", "team", "employee", "binance", "verified", "manager"],
    "recovery-scam": ["recover", "recovery", "get your funds back", "unlock funds", "refund", "reclaim"],
    "otc-private-deal": ["otc", "private deal", "private sale", "special allocation", "whitelist"],
    "investment-lure": ["guaranteed profit", "insider", "double your", "bonus", "yield", "returns"],
    "credential-harvest": ["password", "2fa", "otp", "code", "qr", "seed phrase", "private key"],
    "wallet-bait": ["connect wallet", "approve", "signature", "sign this", "verify wallet"],
    "malware-bait": ["apk", "extension", "download", "install", "plugin", "update app"],
    "romance-trust-build": ["dear", "trust me", "relationship", "love", "baby", "sweetheart"],
    "pressure": ["urgent", "immediately", "right now", "limited", "account at risk", "don't tell anyone", "private"],
    "money-request": ["send funds", "deposit", "fee", "gas fee", "payment first", "upfront"],
}


def analyze(text: str) -> Dict[str, object]:
    t = text.lower()
    hits: Dict[str, List[str]] = {}
    for label, keywords in RULES.items():
        matched = [k for k in keywords if k in t]
        if matched:
            hits[label] = matched

    scam_types = [k for k in [
        "fake-support", "impersonator", "recovery-scam", "otc-private-deal", "investment-lure",
        "credential-harvest", "wallet-bait", "malware-bait", "romance-trust-build"
    ] if k in hits]

    risk = "Low concern"
    if any(k in hits for k in ["credential-harvest", "wallet-bait", "malware-bait", "recovery-scam"]) or ("money-request" in hits and "pressure" in hits):
        risk = "Likely scam"
    elif scam_types or "pressure" in hits or "money-request" in hits:
        risk = "Suspicious"
    elif not text.strip():
        risk = "Inconclusive"

    standout = []
    if "fake-support" in hits or "impersonator" in hits:
        standout.append("Claims authority or trust without trustworthy verification")
    if "pressure" in hits:
        standout.append("Uses urgency, secrecy, or pressure tactics")
    if "credential-harvest" in hits:
        standout.append("Asks for passwords, codes, seed phrase, or other sensitive credentials")
    if "wallet-bait" in hits:
        standout.append("Pushes wallet connection, signing, or approval")
    if "money-request" in hits:
        standout.append("Requests payment, fee, or funds transfer")
    if "recovery-scam" in hits:
        standout.append("Promises recovery or fund return in a way scammers commonly do")
    if "malware-bait" in hits:
        standout.append("Pushes installation or downloads")
    if "romance-trust-build" in hits:
        standout.append("Uses emotional trust-building that can enable manipulation")

    next_step = "Do not trust the sender yet; verify through official public channels."
    if risk == "Likely scam":
        next_step = "Do not reply, do not send funds, do not connect a wallet, and do not share credentials."
    elif risk == "Suspicious":
        next_step = "Slow it down and verify independently before doing anything."

    return {
        "scam_types": scam_types,
        "risk": risk,
        "signals": hits,
        "standout": standout[:4],
        "next_step": next_step,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="Classify likely social-scam patterns from a message.")
    ap.add_argument("text")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    result = analyze(args.text)
    if args.json:
        print(json.dumps(result, indent=2, sort_keys=True))
    else:
        print(result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
