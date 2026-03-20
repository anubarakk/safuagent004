#!/usr/bin/env python3
import argparse
import json
import re
import sys
import urllib.parse
import urllib.request
import uuid
from typing import Any, Dict, List, Optional, Tuple

CHAIN_MAP = {
    "ethereum": {"id": 1, "aliases": ["eth", "ethereum", "mainnet"]},
    "bsc": {"id": 56, "aliases": ["bsc", "bnb", "bnb chain", "binance smart chain", "binance chain"]},
    "base": {"id": 8453, "aliases": ["base"]},
}

EVM_RE = re.compile(r"^0x[a-fA-F0-9]{40}$")


def norm_chain(value: str) -> Optional[Dict[str, Any]]:
    v = value.strip().lower()
    if v.isdigit():
        cid = int(v)
        for name, meta in CHAIN_MAP.items():
            if meta["id"] == cid:
                return {"name": name, "id": cid}
        return None
    for name, meta in CHAIN_MAP.items():
        if v == name or v in meta["aliases"]:
            return {"name": name, "id": meta["id"]}
    return None


def http_get_json(url: str, headers: Optional[Dict[str, str]] = None, timeout: int = 20) -> Tuple[Optional[Any], Optional[str]]:
    req = urllib.request.Request(url, headers=headers or {})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode("utf-8")), None
    except Exception as e:
        return None, str(e)


def http_post_json(url: str, payload: Dict[str, Any], headers: Optional[Dict[str, str]] = None, timeout: int = 20) -> Tuple[Optional[Any], Optional[str]]:
    body = json.dumps(payload).encode("utf-8")
    h = {"Content-Type": "application/json", **(headers or {})}
    req = urllib.request.Request(url, data=body, headers=h, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode("utf-8")), None
    except Exception as e:
        return None, str(e)


def as_float(v: Any) -> Optional[float]:
    try:
        if v is None or v == "":
            return None
        return float(v)
    except Exception:
        return None


def is_truthy_flag(v: Any) -> Optional[bool]:
    if v in (None, ""):
        return None
    if isinstance(v, bool):
        return v
    s = str(v).strip().lower()
    if s in ("1", "true", "yes"):
        return True
    if s in ("0", "false", "no"):
        return False
    return None


def fetch_honeypot(address: str, chain_id: int) -> Dict[str, Any]:
    qs = urllib.parse.urlencode({"address": address, "chainID": str(chain_id)})
    url = f"https://api.honeypot.is/v2/IsHoneypot?{qs}"
    data, error = http_get_json(url)
    return {"ok": error is None and isinstance(data, dict), "error": error, "data": data, "url": url}


def fetch_goplus(address: str, chain_id: int) -> Dict[str, Any]:
    url = f"https://api.gopluslabs.io/api/v1/token_security/{chain_id}?contract_addresses={urllib.parse.quote(address)}"
    data, error = http_get_json(url)
    result = None
    if isinstance(data, dict):
        result = (data.get("result") or {}).get(address.lower()) or (data.get("result") or {}).get(address) or None
    return {"ok": error is None and isinstance(result, dict), "error": error, "data": result, "raw": data, "url": url}


def fetch_binance(address: str, chain_id: int) -> Dict[str, Any]:
    supported = {1: "1", 56: "56", 8453: "8453"}
    if chain_id not in supported:
        return {"ok": False, "error": "unsupported_chain", "data": None, "url": None}
    url = "https://web3.binance.com/bapi/defi/v1/public/wallet-direct/security/token/audit"
    payload = {"binanceChainId": supported[chain_id], "contractAddress": address, "requestId": str(uuid.uuid4())}
    headers = {
        "source": "agent",
        "Accept-Encoding": "identity",
        "User-Agent": "binance-web3/1.4 (Skill)",
    }
    data, error = http_post_json(url, payload, headers=headers)
    result = data.get("data") if isinstance(data, dict) else None
    ok = error is None and isinstance(result, dict) and result.get("hasResult") is True and result.get("isSupported") is True
    return {"ok": ok, "error": error, "data": result, "raw": data, "url": url}


def analyze(address: str, chain: Dict[str, Any], include_binance: bool = True) -> Dict[str, Any]:
    findings: List[str] = []
    warnings: List[str] = []
    avoid_reasons: List[str] = []
    caution_reasons: List[str] = []
    coverage: List[str] = []

    hp = fetch_honeypot(address, chain["id"])
    gp = fetch_goplus(address, chain["id"])
    bn = fetch_binance(address, chain["id"]) if include_binance else {"ok": False, "error": "disabled", "data": None}

    if hp["ok"]:
        coverage.append("Honeypot.is")
        d = hp["data"]
        summary = d.get("summary") or {}
        hres = d.get("honeypotResult") or {}
        sres = d.get("simulationResult") or {}
        cc = d.get("contractCode") or {}
        pair = d.get("pair") or {}

        risk = summary.get("risk")
        if risk is not None:
            findings.append(f"Honeypot.is risk: {risk}")
        ih = is_truthy_flag(hres.get("isHoneypot"))
        if ih is True:
            avoid_reasons.append("Honeypot.is flagged the token as a honeypot")
        elif ih is False:
            findings.append("Honeypot.is did not flag a honeypot in simulation")

        if d.get("simulationSuccess") is False:
            caution_reasons.append("trade simulation did not complete successfully")
        for label, val in (("buy tax", sres.get("buyTax")), ("sell tax", sres.get("sellTax")), ("transfer tax", sres.get("transferTax"))):
            f = as_float(val)
            if f is not None:
                findings.append(f"{label}: {f}%")
                if f > 10:
                    avoid_reasons.append(f"{label} is extremely high at {f}%")
                elif f >= 5:
                    caution_reasons.append(f"{label} is elevated at {f}%")
        open_src = is_truthy_flag(cc.get("openSource"))
        if open_src is False:
            caution_reasons.append("contract code is not open source")
        is_proxy = is_truthy_flag(cc.get("isProxy"))
        if is_proxy is True:
            caution_reasons.append("contract appears to use a proxy pattern")
        liq = as_float(pair.get("liquidity"))
        if liq is not None:
            findings.append(f"liquidity snapshot: ${liq:,.2f}")
            if liq < 10000:
                caution_reasons.append("liquidity appears very low")
        flags = d.get("flags") or []
        if flags:
            caution_reasons.append("provider returned additional warning flags")
            findings.append("flags: " + ", ".join(map(str, flags[:5])))
    else:
        warnings.append(f"Honeypot.is unavailable or incomplete: {hp.get('error') or 'no result'}")

    if gp["ok"]:
        coverage.append("GoPlus")
        d = gp["data"]
        for key, label in [
            ("cannot_buy", "buying may be blocked"),
            ("cannot_sell_all", "selling all tokens may be blocked"),
            ("can_take_back_ownership", "ownership can be retaken"),
            ("anti_whale_modifiable", "anti-whale settings are modifiable"),
            ("owner_change_balance", "owner can change balances"),
            ("hidden_owner", "hidden owner pattern detected"),
            ("selfdestruct", "contract may support self-destruct"),
            ("transfer_pausable", "transfers can be paused"),
            ("is_blacklisted", "blacklist capability detected"),
            ("is_whitelisted", "whitelist control detected"),
            ("slippage_modifiable", "slippage settings are modifiable"),
            ("is_mintable", "token appears mintable"),
        ]:
            flag = is_truthy_flag(d.get(key))
            if flag is True:
                if key in {"cannot_buy", "cannot_sell_all", "owner_change_balance", "hidden_owner", "is_blacklisted"}:
                    avoid_reasons.append(label)
                else:
                    caution_reasons.append(label)
        open_src = is_truthy_flag(d.get("is_open_source"))
        if open_src is False:
            caution_reasons.append("GoPlus indicates code is not open source")
        is_proxy = is_truthy_flag(d.get("is_proxy"))
        if is_proxy is True:
            caution_reasons.append("GoPlus indicates a proxy contract")
        for label, key in (("buy tax", "buy_tax"), ("sell tax", "sell_tax")):
            f = as_float(d.get(key))
            if f is not None:
                findings.append(f"GoPlus {label}: {f}%")
                if f > 10:
                    avoid_reasons.append(f"GoPlus reports {label} above 10%")
                elif f >= 5:
                    caution_reasons.append(f"GoPlus reports elevated {label} of {f}%")
        creator_pct = as_float(d.get("creator_percent"))
        if creator_pct is not None and creator_pct > 10:
            caution_reasons.append(f"creator holds a notable share: {creator_pct}%")
    else:
        warnings.append(f"GoPlus unavailable or incomplete: {gp.get('error') or 'no result'}")

    if include_binance:
        if bn["ok"]:
            coverage.append("Binance token audit")
            d = bn["data"]
            level = d.get("riskLevelEnum") or d.get("riskLevel")
            findings.append(f"Binance risk level: {level}")
            extra = d.get("extraInfo") or {}
            for label, val in (("buy tax", extra.get("buyTax")), ("sell tax", extra.get("sellTax"))):
                f = as_float(val)
                if f is not None:
                    findings.append(f"Binance {label}: {f}%")
                    if f > 10:
                        avoid_reasons.append(f"Binance reports {label} above 10%")
                    elif f >= 5:
                        caution_reasons.append(f"Binance reports elevated {label} of {f}%")
            for item in d.get("riskItems") or []:
                for detail in item.get("details") or []:
                    if detail.get("isHit"):
                        title = detail.get("title") or item.get("name") or "risk flag"
                        if str(detail.get("riskType", "")).upper() == "RISK":
                            avoid_reasons.append(f"Binance flagged: {title}")
                        else:
                            caution_reasons.append(f"Binance warning: {title}")
        else:
            warnings.append(f"Binance token audit unavailable or unsupported: {bn.get('error') or 'no result'}")

    if len(coverage) == 0:
        verdict = "Inconclusive"
    elif avoid_reasons:
        verdict = "Avoid"
    elif len(caution_reasons) >= 2:
        verdict = "High caution"
    elif len(caution_reasons) == 1:
        verdict = "High caution"
    else:
        verdict = "No major red flags found"

    if len(coverage) < 2:
        warnings.append("partial coverage: fewer than two providers returned usable data")
        if verdict == "No major red flags found":
            verdict = "Inconclusive"

    return {
        "chain": chain,
        "contract": address,
        "coverage": coverage,
        "verdict": verdict,
        "avoid_reasons": sorted(set(avoid_reasons)),
        "caution_reasons": sorted(set(caution_reasons)),
        "findings": findings,
        "warnings": warnings,
        "raw": {"honeypot": hp, "goplus": gp, "binance": bn},
    }


def print_human(report: Dict[str, Any]) -> None:
    print(f"Chain: {report['chain']['name']} ({report['chain']['id']})")
    print(f"Contract: {report['contract']}")
    print("Coverage: " + (", ".join(report["coverage"]) if report["coverage"] else "none"))
    print(f"Top verdict: {report['verdict']}")
    if report["avoid_reasons"]:
        print("Critical reasons:")
        for x in report["avoid_reasons"]:
            print(f"- {x}")
    if report["caution_reasons"]:
        print("Warnings:")
        for x in report["caution_reasons"]:
            print(f"- {x}")
    if report["findings"]:
        print("Key findings:")
        for x in report["findings"][:10]:
            print(f"- {x}")
    if report["warnings"]:
        print("Important limits:")
        for x in report["warnings"]:
            print(f"- {x}")
    print("Next safe action:")
    if report["verdict"] == "Avoid":
        print("- Do not buy, approve, or connect a wallet to this token.")
    elif report["verdict"] == "Inconclusive":
        print("- Do not rely on this result alone; wait for deeper review or better coverage.")
    else:
        print("- Keep caution high and avoid wallet approvals unless you fully trust the project.")
    print("⚠️ This review is for security reference only, not investment advice. Low risk does not mean safe.")


def detect_chain(address: str, include_binance: bool = True) -> Dict[str, Any]:
    candidates = []
    for name in ("ethereum", "bsc", "base"):
        chain = {"name": name, "id": CHAIN_MAP[name]["id"]}
        report = analyze(address, chain, include_binance=include_binance)
        score = 0
        score += len(report.get("coverage") or []) * 10
        score += len(report.get("findings") or [])
        if report.get("coverage"):
            candidates.append({"chain": chain, "score": score, "report": report})
    candidates.sort(key=lambda x: x["score"], reverse=True)
    exact = candidates[0] if candidates else None
    ambiguous = len(candidates) > 1 and candidates[0]["score"] == candidates[1]["score"]
    return {"candidates": candidates, "best": exact, "ambiguous": ambiguous}


def main() -> int:
    ap = argparse.ArgumentParser(description="Check a token contract with free security sources.")
    ap.add_argument("address")
    ap.add_argument("chain", nargs="?", help="Chain name or numeric chain id, e.g. bsc, ethereum, base, 56")
    ap.add_argument("--no-binance", action="store_true", help="Disable Binance token audit")
    ap.add_argument("--json", action="store_true", help="Emit JSON")
    args = ap.parse_args()

    if not EVM_RE.match(args.address):
        print("Malformed EVM contract address.", file=sys.stderr)
        return 2

    if args.chain:
        chain = norm_chain(args.chain)
        if not chain:
            print("Unsupported or unknown chain. Supported today: ethereum(1), bsc(56), base(8453)", file=sys.stderr)
            return 2
        report = analyze(args.address, chain, include_binance=not args.no_binance)
        if args.json:
            print(json.dumps(report, indent=2, sort_keys=True))
        else:
            print_human(report)
        return 0

    detection = detect_chain(args.address, include_binance=not args.no_binance)
    if args.json:
        print(json.dumps(detection, indent=2, sort_keys=True))
        return 0
    if not detection["candidates"]:
        print("No supported-chain match found. Please provide the chain: ethereum, bsc, or base.")
        return 1
    if detection["ambiguous"]:
        names = ", ".join(c["chain"]["name"] for c in detection["candidates"][:3])
        print(f"Multiple plausible chain matches found: {names}. Please confirm the chain.")
        return 1
    print(f"Detected likely chain: {detection['best']['chain']['name']}")
    print_human(detection["best"]["report"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
