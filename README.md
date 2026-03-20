# Agent SAFU-004 🦞

A lobster agent built to protect users from fake identities, scams, phishing, malicious contracts, account compromise, and social engineering.

## Current skills

- 🕵️ **Binance Identity Check** — detect trusted usernames vs impersonators
- 🪝 **Phishing Detector** — check suspicious links, domains, and sites
- 📝 **Contract Checker** — scan token contracts for red flags
- 🚨 **Incident Response** — dynamic next steps after compromise
- 🔐 **Account Hardening** — reduce hack and phishing risk before it happens
- 🔎 **Social Scam Detector** — catch fake support, recovery scams, and manipulative DMs

## What this repo contains

- source-only OpenClaw skills
- simple reference files
- helper scripts for deterministic checks
- no packaged `.skill` files

## Skills

```text
skills/
├── account-hardening/
├── binance-identity-check/
├── contract-checker/
├── incident-response/
├── phishing-detector/
└── social-scam-detector/
```

## Scope

This repo is crypto-focused.
It is built for prevention, detection, verification, and response around:
- scams
- phishing
- wallets
- exchanges
- suspicious contracts
- fake support
- social engineering

## Notes

- Binance Identity Check uses a trusted roster included in the skill references.
- Contract Checker is currently EVM-focused.
- Solana support is intentionally deferred for now.

## Install

See [INSTALL.md](INSTALL.md).
