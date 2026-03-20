#!/usr/bin/env python3
import argparse
import ipaddress
import json
import posixpath
import re
import socket
import urllib.error
import urllib.parse
import urllib.request
from typing import Any, Dict, List, Optional

SHORTENERS = {
    "bit.ly", "tinyurl.com", "t.co", "goo.gl", "rb.gy", "cutt.ly", "is.gd", "tiny.cc", "ow.ly"
}
DOWNLOAD_EXTS = {".apk", ".exe", ".msi", ".dmg", ".zip", ".rar", ".crx"}
SUSPICIOUS_WORDS = {
    "login", "verify", "verification", "secure", "support", "recovery", "unlock", "kyc", "wallet",
    "airdrop", "claim", "bonus", "giveaway", "update", "plugin", "extension", "seed", "phrase"
}
BRANDS = {
    "Binance": ["binance.com"],
    "Coinbase": ["coinbase.com"],
    "MetaMask": ["metamask.io"],
    "Trust Wallet": ["trustwallet.com"],
    "Phantom": ["phantom.app"],
    "Telegram": ["telegram.org", "t.me"],
    "Facebook": ["facebook.com", "fb.com"],
    "Instagram": ["instagram.com"],
    "Google": ["google.com", "accounts.google.com", "gmail.com"],
    "Apple": ["apple.com", "icloud.com"],
    "Microsoft": ["microsoft.com", "live.com", "outlook.com"],
    "Discord": ["discord.com", "discord.gg"],
    "PayPal": ["paypal.com"],
    "X / Twitter": ["x.com", "twitter.com"],
}


def normalize_input(raw: str) -> str:
    text = raw.strip()
    m = re.search(r"((?:https?://)?[^\s/$.?#].[^\s]*)", text)
    value = m.group(1) if m else text
    if not re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*://", value):
        value = "https://" + value
    return value


def parse_url(raw: str) -> Dict[str, Any]:
    normalized = normalize_input(raw)
    parsed = urllib.parse.urlparse(normalized)
    host = (parsed.hostname or "").lower().strip(".")
    return {
        "input": raw,
        "normalized_url": normalized,
        "scheme": parsed.scheme.lower(),
        "hostname": host,
        "path": parsed.path or "/",
        "query": parsed.query or "",
        "netloc": parsed.netloc,
    }


def is_ip_host(host: str) -> bool:
    try:
        ipaddress.ip_address(host)
        return True
    except Exception:
        return False


def is_private_or_local(host: str) -> bool:
    try:
        ip = ipaddress.ip_address(host)
        return ip.is_private or ip.is_loopback or ip.is_link_local
    except Exception:
        return host in {"localhost"}


def host_matches_anchor(host: str, anchor: str) -> bool:
    return host == anchor or host.endswith("." + anchor)


def detect_brand_target(host: str) -> Optional[str]:
    for brand, anchors in BRANDS.items():
        for anchor in anchors:
            if host_matches_anchor(host, anchor):
                return brand
    for brand in BRANDS.keys():
        if brand.lower().replace(" ", "") in host.replace("-", "").replace(".", ""):
            return brand
    return None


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


def host_labels(host: str) -> List[str]:
    return [x for x in host.split('.') if x]


def detect_impersonation(host: str) -> List[str]:
    flags = []
    compact_host = host.replace('-', '').replace('.', '').lower()
    labels = host_labels(host)
    for brand, anchors in BRANDS.items():
        brand_token = brand.lower().replace(' ', '').replace('/', '')
        if brand_token in compact_host and not any(host_matches_anchor(host, a) for a in anchors):
            flags.append(f"brand impersonation risk for {brand}")
        for label in labels:
            cleaned = re.sub(r'[^a-z0-9]', '', label.lower())
            if not cleaned or cleaned == brand_token:
                continue
            if abs(len(cleaned) - len(brand_token)) <= 2 and levenshtein(cleaned, brand_token) == 1:
                flags.append(f"possible typosquat of {brand}")
                break
    return flags


def extract_download_flag(path: str) -> Optional[str]:
    ext = posixpath.splitext(path.lower())[1]
    if ext in DOWNLOAD_EXTS:
        return f"suspicious download file extension: {ext}"
    return None


def fetch_page(url: str, timeout: int = 15) -> Dict[str, Any]:
    headers = {"User-Agent": "Mozilla/5.0 phishing-detector"}
    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            final_url = resp.geturl()
            content_type = resp.headers.get("Content-Type", "")
            body = resp.read(65536).decode("utf-8", errors="ignore")
            title = None
            m = re.search(r"<title[^>]*>(.*?)</title>", body, re.I | re.S)
            if m:
                title = re.sub(r"\s+", " ", m.group(1)).strip()
            return {
                "ok": True,
                "final_url": final_url,
                "content_type": content_type,
                "title": title,
                "snippet": re.sub(r"\s+", " ", body[:500]).strip(),
                "error": None,
            }
    except Exception as e:
        return {"ok": False, "final_url": None, "content_type": None, "title": None, "snippet": None, "error": str(e)}


def analyze(raw: str, do_fetch: bool = True) -> Dict[str, Any]:
    p = parse_url(raw)
    host = p["hostname"]
    flags: List[str] = []
    notes: List[str] = []
    verdict = "Safe-looking"

    if not host:
        return {"ok": False, "error": "missing hostname", "verdict": "Inconclusive"}

    if p["scheme"] not in {"http", "https"}:
        flags.append(f"unusual URL scheme: {p['scheme']}")
    if p["scheme"] != "https":
        flags.append("not using HTTPS")
    if is_ip_host(host):
        flags.append("raw IP address host")
        if is_private_or_local(host):
            flags.append("private or local network host")
    elif host == "localhost":
        flags.append("localhost host")
    if "xn--" in host:
        flags.append("punycode / IDN hostname")
    if host in SHORTENERS:
        flags.append("URL shortener used")
    if host.count(".") >= 4:
        flags.append("very deep subdomain chain")

    dl = extract_download_flag(p["path"])
    if dl:
        flags.append(dl)

    all_text = " ".join([host, p["path"], p["query"]]).lower()
    matched_words = sorted({w for w in SUSPICIOUS_WORDS if w in all_text})
    if matched_words:
        flags.append("suspicious keywords: " + ", ".join(matched_words[:6]))

    brand = detect_brand_target(host) or "Unknown"
    flags.extend(detect_impersonation(host))

    fetch = None
    if do_fetch:
        fetch = fetch_page(p["normalized_url"])
        if fetch["ok"]:
            final_parsed = parse_url(fetch["final_url"])
            final_host = final_parsed["hostname"]
            if final_host and final_host != host:
                notes.append(f"redirects to {final_host}")
                flags.extend(detect_impersonation(final_host))
            title_blob = (fetch.get("title") or "") + " " + (fetch.get("snippet") or "")
            lower_blob = title_blob.lower()
            blob_hits = sorted({w for w in SUSPICIOUS_WORDS if w in lower_blob})
            if blob_hits:
                flags.append("page content contains phishing-style bait: " + ", ".join(blob_hits[:6]))
            if any(x in lower_blob for x in ["seed phrase", "recovery phrase", "import wallet", "connect wallet", "verify your account", "account suspended"]):
                flags.append("page content contains high-risk phishing prompts")
            if any(x in lower_blob for x in ["download apk", ".apk", "browser extension", "install extension", "download now"]):
                flags.append("page content contains suspicious download/install prompts")
        else:
            notes.append(f"live fetch failed: {fetch['error']}")

    strong = [f for f in flags if any(x in f for x in ["brand impersonation", "raw IP", "punycode", "download", "private or local", "URL shortener used"]) ]
    if strong or any("seed" in f or "phrase" in f for f in flags):
        verdict = "Likely phishing"
    elif flags:
        verdict = "Suspicious"
    elif fetch and not fetch["ok"]:
        verdict = "Inconclusive"

    return {
        "ok": True,
        "input": raw,
        "normalized_url": p["normalized_url"],
        "domain": host,
        "https": p["scheme"] == "https",
        "brand_target": brand,
        "flags": sorted(set(flags)),
        "notes": notes,
        "verdict": verdict,
        "fetch": fetch,
    }


def print_human(r: Dict[str, Any]) -> None:
    print("🛡️ Website Safety Check")
    print()
    print(f"🔗 URL: {r['normalized_url']}")
    print(f"🌐 Domain: {r['domain']}")
    print()
    print("Validation")
    print()
    print(f"🔐 HTTPS: {'Yes' if r['https'] else 'No'}")
    print(f"🏷️ Brand target: {r['brand_target']}")
    print("⚠️ Flags: " + (", ".join(r['flags'][:4]) if r['flags'] else 'none obvious'))
    print()
    print("Action")
    print()
    print(f"🚦 Verdict: {r['verdict']}")
    if r['verdict'] == 'Likely phishing':
        step = 'Do not log in, connect a wallet, or download anything. Use the official site/app manually.'
    elif r['verdict'] == 'Suspicious':
        step = 'Avoid interacting until verified through an official app, bookmark, or trusted source.'
    elif r['verdict'] == 'Inconclusive':
        step = 'Treat with caution and verify through official channels before interacting.'
    else:
        step = 'Still verify through official channels before entering credentials or connecting a wallet.'
    print(f"🛡️ Next step: {step}")
    print("Security reference only. Verify through official channels.")


def main() -> int:
    ap = argparse.ArgumentParser(description='Check a website/domain for phishing indicators.')
    ap.add_argument('input')
    ap.add_argument('--no-fetch', action='store_true')
    ap.add_argument('--json', action='store_true')
    args = ap.parse_args()

    result = analyze(args.input, do_fetch=not args.no_fetch)
    if args.json:
        print(json.dumps(result, indent=2, sort_keys=True))
    else:
        print_human(result)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
