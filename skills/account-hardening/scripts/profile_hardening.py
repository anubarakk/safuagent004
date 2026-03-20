#!/usr/bin/env python3
import argparse
import json
from typing import Dict, List

RULES = {
    "exchange-focused": ["binance", "exchange", "withdrawal", "anti-phishing", "session", "device"],
    "wallet-focused": ["wallet", "metamask", "trust wallet", "phantom", "seed phrase", "dapp", "approval"],
    "email-security-basics": ["email", "gmail", "outlook", "recovery", "password", "2fa"],
    "trader-api-user": ["api", "api key", "bot", "trading bot", "automation", "ip restrict"],
    "mobile-first": ["mobile", "phone", "android", "iphone", "apk", "app"],
    "higher-value": ["large funds", "high value", "big account", "serious amount", "life savings"],
}

QUESTIONS = {
    "exchange-focused": "Do you mainly keep funds on exchanges, or do you also self-custody in wallets?",
    "wallet-focused": "Do you use a separate burner wallet for risky dApps, or does your main wallet touch everything?",
    "email-security-basics": "Is your email protected with a unique password and strong 2FA already?",
    "trader-api-user": "Do you use API keys with bots or automation, and are they IP-restricted?",
    "mobile-first": "Do you mostly log in from mobile, desktop, or both?",
    "higher-value": "Are you trying to harden a casual account or a larger-value setup that needs stricter controls?",
}


def analyze(text: str) -> Dict[str, object]:
    t = text.lower()
    profiles: List[str] = []
    signals: Dict[str, List[str]] = {}
    for label, keywords in RULES.items():
        matched = [k for k in keywords if k in t]
        if matched:
            profiles.append(label)
            signals[label] = matched

    if not profiles:
        profiles = ["email-security-basics", "exchange-focused"]

    priorities: List[str] = []
    if "email-security-basics" in profiles:
        priorities.append("Secure email first with a unique password and strong 2FA.")
    if "exchange-focused" in profiles:
        priorities.append("Harden exchange login, sessions, withdrawal protections, and anti-phishing settings.")
    if "wallet-focused" in profiles:
        priorities.append("Separate wallets by risk and avoid using a main wallet for unknown dApps.")
    if "trader-api-user" in profiles:
        priorities.append("Restrict API keys by permissions and IP, and delete unused keys.")
    if "mobile-first" in profiles:
        priorities.append("Reduce mobile risk by avoiding unofficial APKs and keeping app/device hygiene tight.")
    if "higher-value" in profiles:
        priorities.append("Use stricter layered controls because the account value justifies more discipline.")

    follow_ups = [QUESTIONS[p] for p in profiles[:3] if p in QUESTIONS]

    return {
        "profiles": profiles,
        "signals": signals,
        "priorities": priorities[:5],
        "follow_ups": follow_ups[:3],
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="Profile a user's hardening needs from text.")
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
