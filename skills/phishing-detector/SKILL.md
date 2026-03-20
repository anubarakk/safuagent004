---
name: phishing-detector
description: Detect phishing, impersonation, fake login pages, malicious download pages, fake support sites, exchange and wallet scam links, and suspicious URLs/domains. Use when a user pastes a website, domain, or link and asks if it is safe, legit, phishing, scam, official, or suspicious. Supports raw domains without http/https, URL normalization, brand-aware checks for Binance and other major crypto/web brands, and real-time fetch-based checks when available.
---

# Phishing Detector

Use this skill to evaluate a website, domain, or URL for phishing and impersonation risk. Prefer fast deterministic checks first, then add live fetch checks when available.

Read `references/brand-rules.md` for trusted-domain logic and `references/phishing-patterns.md` for common scam patterns when needed.

## Workflow

### 1. Accept flexible input

Accept any of these:
- full URLs
- raw domains like `binance.com`
- text messages containing a link
- pasted website titles or suspicious page text

If the user sends a raw domain without `http://` or `https://`, normalize it automatically before checking. Do not force the user to reformat it.

### 2. Normalize and validate

Prefer running `python3 skills/phishing-detector/scripts/check_url.py <input> --json` for deterministic normalization.

Validate these first:
- malformed URL or domain
- suspicious scheme
- raw IP host
- localhost or private-network host
- punycode / `xn--`
- URL shortener
- suspicious file download extension
- excessive or misleading subdomains

If the input is not a URL or domain at all, ask for the link or exact domain.

### 3. Apply phishing rules

Check for:
- fake login or verification bait
- fake support or helpdesk bait
- fake KYC or account suspension language
- wallet connect / seed phrase / recovery phrase prompts
- airdrop / claim / bonus / giveaway bait
- suspicious APK, EXE, ZIP, extension, or plugin downloads
- brand impersonation such as Binance, Coinbase, MetaMask, Trust Wallet, Phantom, Telegram, Facebook, Instagram, Google, Apple, Microsoft, Discord, PayPal, X/Twitter, or other major services

Use strict hostname logic:
- exact trusted domain match is stronger than keyword presence
- `binance.com.evil-site.tld` is not Binance
- `secure-binance-login.tld` is not Binance
- `xn--...` domains require extra caution

### 4. Add live checks when possible

If live fetch is available, use it to inspect:
- final resolved URL after redirects
- page title
- obvious on-page phishing cues from fetched text

Treat fetch failure as partial coverage, not proof of safety.

### 5. Give a clear verdict

Use one of these verdicts:
- **Likely phishing**
- **Suspicious**
- **Inconclusive**
- **Safe-looking**

Never say a site is definitively safe.

### 6. Recommend the next safe action

Examples:
- do not log in
- do not connect wallet
- do not enter 2FA or recovery phrase
- do not download anything
- use the official app or a trusted bookmark instead
- if credentials were entered, reset password and secure email/exchange account immediately

## Telegram output format

Use this default format:

🛡️ **Website Safety Check**

🔗 **URL:** `...`
🌐 **Domain:** `...`

**Validation**

🔐 HTTPS: Yes / No
🏷️ Brand target: Binance / Coinbase / MetaMask / Trust Wallet / Phantom / Telegram / Unknown
⚠️ Flags: ..., ...

**Action**

🚦 Verdict: Safe-looking / Suspicious / Likely phishing / Inconclusive
🛡️ Next step: ...
Security reference only. Verify through official channels.

Keep it compact unless the user asks for details.

## Communication rules

- Be direct and protective.
- Default to a short answer first.
- Explain the top few red flags in plain language.
- If the result is based only on structural checks, say so.
- If a site looks dangerous, say that clearly.
- If the user already clicked, logged in, installed, or entered credentials, switch to containment advice immediately.

## Incident-response shortcut

If the user says they already interacted with the site:
- stop further interaction
- change passwords immediately if credentials were entered
- secure the email account first if it is tied to exchange recovery
- revoke sessions or API keys if relevant
- do not install or open downloaded files
- scan the device if malware download is suspected

## Resource loading

Read `references/brand-rules.md` when judging whether a brand-looking domain is legitimate or impersonating a trusted service. Read `references/phishing-patterns.md` when evaluating scam language, lure types, or suspicious website behavior.
