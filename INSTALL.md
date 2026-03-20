# Install SAFU Skills

## 1) Copy the skills folder

Copy the repo's `skills/` directory into your OpenClaw workspace.

Expected location:

```text
<your-workspace>/skills/
```

## 2) Result should look like this

```text
skills/
├── account-hardening/
├── binance-identity-check/
├── contract-checker/
├── incident-response/
├── phishing-detector/
└── social-scam-detector/
```

## 3) Restart OpenClaw / reload skills

If your environment requires a restart for skills or command menus to refresh, restart after copying.

## 4) Use naturally

Example prompts:

- `check this CA 0x...`
- `is this site phishing? binance-login-secure.net`
- `i installed a fake apk what should i do?`
- `help me secure my account`
- `is this dm a scam?`
- `is @ribka7 real?`

## Notes

- These are source-only skills.
- No packaged `.skill` files are required.
- Binance Identity Check includes a human-maintained trusted roster.
- Some skills use helper scripts for deterministic checks.

## Recommended usage

- use **Contract Checker** before touching unknown tokens
- use **Phishing Detector** before opening or trusting a link
- use **Incident Response** immediately after exposure or compromise
- use **Account Hardening** to reduce risk before anything happens
- use **Social Scam Detector** for suspicious DMs, group messages, or recovery claims
- use **Binance Identity Check** to verify trusted usernames vs impersonators
