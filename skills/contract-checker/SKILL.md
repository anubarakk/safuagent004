---
name: contract-checker
description: Check a pasted token contract address for scam, honeypot, tax, liquidity, proxy, ownership, and other security red flags using free no-key sources plus manual SAFU review. Use when a user asks to audit a contract, check a CA, test whether a token is safe, review a honeypot risk, inspect buy/sell taxes, or sanity-check a token before buying, swapping, approving, or connecting a wallet.
---

# Contract Checker

## Overview

Use this skill to review a token contract address with a safety-first mindset. Prefer free no-key sources, combine multiple signals, and give a plain-English risk summary without giving trading advice.

Read `references/free-sources.md` before querying providers if you need endpoint details or response field reminders.

## Workflow

### 1. Collect the minimum input

Ask for these only if missing:
- contract address
- chain name or chain id

Accept raw pasted contract addresses. If the user pastes only a CA, ask one short follow-up for the chain.

### 2. Validate before querying

Perform quick sanity checks:
- confirm the address format matches the claimed chain
- reject obviously malformed addresses
- if the chain is unknown, ask first; if the user still does not know, try supported-chain detection rather than guessing silently
- if multiple supported chains return plausible results, do not choose one silently
- if the user provides a ticker or token name instead of a CA, ask for the actual contract address

If the input is invalid, stop and explain what is missing.

### 3. Query free sources

Prefer this order:
1. Honeypot.is for simulation, taxes, honeypot result, liquidity, open-source/proxy hints
2. GoPlus for ownership and token-security flags
3. If a source fails, continue with the others and mark the result as partial

Do not claim a full audit when only one source responds.

### 4. Apply manual SAFU review

Even if provider results look clean, explicitly check for these red flags in the returned data:
- honeypot or sell restriction indicators
- high buy/sell/transfer taxes
- missing or very low liquidity
- unverified or closed-source contract code
- proxy contract or upgradeability risk
- blacklist, whitelist, pause, mint, fee-modification, anti-whale, or ownership-retake capability
- inability to buy or sell all
- unsupported chain or incomplete provider coverage
- contradictory results between providers

Treat missing data as uncertainty, not safety.

### 5. Produce a safety-first verdict

Use one of these verdicts:
- **Avoid**: critical red flags or strong scam indicators
- **High caution**: multiple warnings, partial data, or meaningful uncertainty
- **Inconclusive**: not enough trustworthy data to assess
- **No major red flags found**: limited to the checks performed; never call it safe

Never say:
- “safe”
- “guaranteed legit”
- “buy approved”
- anything that sounds like financial advice

### 6. Recommend the next safe action

Keep recommendations operational and defensive:
- do not buy or connect wallet
- do not grant approvals
- use a burner wallet if the user insists on testing
- wait for deeper review / verified source / stronger liquidity
- revoke approvals and move funds if the user already interacted with something malicious

## Risk heuristics

### Immediate avoid signals

Treat these as strong reasons to say **Avoid** unless there is compelling contradictory evidence:
- `isHoneypot = true`
- cannot sell / cannot sell all
- confiscatory taxes, especially above 10%
- explicit scam flags from a provider
- blacklisting or ownership controls that can trap holders
- no meaningful liquidity combined with aggressive marketing claims

### High-caution signals

Treat these as **High caution** unless the rest of the picture is unusually strong:
- proxy contract
- source not open / not verified
- ownership can be retaken or privileges can be modified
- anti-whale or fee parameters can be changed
- incomplete simulation data
- one provider succeeds but the other fails
- new or thin liquidity

### Tax guidance

Use this as a practical rule of thumb:
- under 5%: lower concern, still not safe
- 5% to 10%: warning
- above 10%: severe concern

If taxes differ sharply between sources, highlight the mismatch.

## Response format

Use concise bullet points, not a markdown table.

Preferred structure:
- **Chain:**
- **Contract:**
- **Coverage:** which providers responded
- **Top verdict:** Avoid / High caution / Inconclusive / No major red flags found
- **Key findings:** 3-6 bullets
- **Important limits:** what is unknown or unsupported
- **Next safe action:** operational guidance
- **Disclaimer:** `⚠️ This review is for security reference only, not investment advice. Low risk does not mean safe.`

## Communication rules

- Be direct, protective, and compact.
- Use light emoji for scan readability, not decoration spam.
- Explain red flags in plain language.
- If the result is partial, say so early.
- If the token looks dangerous, say that clearly.
- If the user has already connected a wallet, switch into incident-response mode and prioritize containment.
- Do not overstate confidence.
- Default to a short summary first; expand only if the user asks.

## Incident-response shortcut

If the user says they already approved, signed, connected, or bought:
- tell them not to approve anything else
- move remaining assets to a clean wallet if needed
- revoke approvals from a trusted revoke tool or block explorer
- secure exchange accounts and email if compromise is broader than a wallet
- review recent transactions and suspicious permissions

## Resource loading

Read `references/free-sources.md` for endpoint patterns, field reminders, and source-specific cautions when you need to query the providers. Prefer running `python3 skills/contract-checker/scripts/check_contract.py <CA> <chain> --json` for deterministic normalization when the environment allows local execution.
ou need to query the providers.
er/scripts/check_contract.py <CA> <chain> --json` for deterministic normalization when the environment allows local execution.
ou need to query the providers.
