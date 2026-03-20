#!/usr/bin/env python3
import argparse
import json
from typing import Dict, List

RULES = {
    "wallet": ["wallet", "connect wallet", "approved", "approve", "allowance", "permit", "signed", "signature", "metamask", "trust wallet", "phantom"],
    "credentials": ["password", "2fa", "otp", "code", "login", "logged in", "qr"],
    "exchange": ["binance", "exchange", "api key", "withdrawal", "whitelist", "device", "session", "account"],
    "malware": ["apk", "extension", "downloaded", "installed", "malware", "virus", "remote access", "teamviewer", "anydesk"],
    "social": ["support", "admin", "moderator", "angel", "dm", "message", "impersonat", "recovery scam"],
    "link": ["clicked", "link", "site", "website", "url", "domain", "phishing"],
    "funds_moving": ["drained", "withdrawal", "funds moving", "stolen", "sent", "transfer out"],
}

QUESTIONS = {
    "link": "Did you only click the link, or did you also log in, connect a wallet, sign, approve, or download something?",
    "credentials": "Did you enter only your exchange password, or also email credentials, 2FA code, or a QR login?",
    "wallet": "Did you only connect the wallet, or did you also sign a message or approve token spending?",
    "malware": "Did you install an APK, browser extension, or other software, and are you still using that device?",
    "exchange": "Is your email tied to this exchange account, and do you still have account access right now?",
    "social": "What exactly did you share: nothing, screenshots, password, code, seed phrase, remote access, or funds?",
}


def analyze(text: str) -> Dict[str, object]:
    t = text.lower()
    hits: Dict[str, List[str]] = {}
    for label, keywords in RULES.items():
        matched = [k for k in keywords if k in t]
        if matched:
            hits[label] = matched

    incident_types = []
    for label in ["exchange", "credentials", "wallet", "malware", "social", "link"]:
        if label in hits:
            incident_types.append(label)

    urgency = "Precautionary"
    if "funds_moving" in hits or "malware" in hits or ("credentials" in hits and "exchange" in hits) or ("wallet" in hits and ("approved" in t or "permit" in t or "drained" in t)):
        urgency = "Critical"
    elif incident_types:
        urgency = "High"

    top_actions = []
    if urgency == "Critical":
        top_actions.append("Stop further interaction immediately and focus on containment first.")
    if "exchange" in hits or "credentials" in hits:
        top_actions.append("Secure the linked email first if it may be exposed, then secure the exchange account from a clean device.")
    if "wallet" in hits:
        top_actions.append("Stop using the exposed wallet on the suspicious site and review approvals or recent signatures.")
    if "malware" in hits:
        top_actions.append("Do not trust the affected device for sensitive logins until it is checked or replaced.")
    if "social" in hits:
        top_actions.append("Stop engaging with the impersonator and determine exactly what was shared.")
    if not top_actions:
        top_actions.append("Clarify what happened so the response can be narrowed quickly.")

    follow_ups = []
    for key in ["link", "credentials", "wallet", "malware", "exchange", "social"]:
        if key in hits:
            follow_ups.append(QUESTIONS[key])
    if not follow_ups:
        follow_ups.append("What exactly happened: clicked, logged in, connected wallet, signed, approved, installed, or shared credentials?")

    return {
        "incident_types": incident_types,
        "urgency": urgency,
        "signals": hits,
        "top_actions": top_actions[:4],
        "follow_ups": follow_ups[:3],
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="Classify a security incident from user text.")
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
