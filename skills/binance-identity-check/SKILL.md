---
name: binance-identity-check
description: Verify whether a claimed Binance-related username matches a trusted roster or looks like an impersonator. Use when a user asks whether a Telegram, X, Discord, or Binance-team account is real, trusted, affiliated, unverified, or possibly impersonating a known Binance admin, angel, associate, bot, team member, or affiliated account.
---

# Binance Identity Check

Use this skill to compare a claimed username against a trusted Binance roster and detect likely impersonation. This skill is about identity verification, not general scam-message analysis.

Accept usernames with or without `@`. Normalize both forms to the same value.

Read `references/trusted-roster.md` and prefer running `python3 skills/binance-identity-check/scripts/check_identity.py <username> [--platform tg|x|discord|team] --json` for deterministic checks.

## Core principles

- Do not prove trust from username alone without the trusted roster.
- Treat platform as part of the identity.
- An exact trusted match is useful, but behavior can still be suspicious.
- A visually similar name is a serious impersonation signal.

## Workflow

### 1. Normalize the input

Normalize by:
- trimming spaces
- removing leading `@`
- lowercasing

Treat `@ribka7` and `ribka7` as the same username.

### 2. Check the trusted roster

Look for:
- exact match on the requested platform
- exact match on a different platform
- no exact match
- near match / typo match
- homoglyph / lookalike match

### 3. Use these result types

- **Trusted roster match**
- **No trusted roster match**
- **Possible impersonator**
- **Cross-platform mismatch**

### 4. Explain the safety meaning

If matched:
- state platform
- state role/type
- remind that even trusted entries should not ask for sensitive information in DMs

If not matched:
- say it is not verified in the trusted roster

If similar to a trusted one:
- say it may be impersonating the trusted username

If matched on another platform only:
- explain that the username is known elsewhere but not verified on this platform

## Output format

### Trusted match

🛡️ **Identity Verification**

👤 **Username:** `@...`
🌐 **Platform:** ...
🏷️ **Role:** ...

✅ **Trusted roster match**

⚠️ Still verify behavior if the person asks for anything sensitive.

**Next**
🛡️ Send the message too if you want a scam-behavior check.

### No match

🛡️ **Identity Verification**

👤 **Username:** `@...`
🌐 **Platform:** ...
🏷️ **Role:** Unknown

❌ **No trusted roster match**

⚠️ Do not trust role claims without public verification.

**Next**
🛡️ If they claim to be support/admin/angel/team, verify through the official public channel — not DM.

### Possible impersonator

🛡️ **Identity Verification**

👤 **Username:** `@...`
🌐 **Platform:** ...
🏷️ **Role:** Unknown

🚨 **Possible impersonator**

⚠️ This username looks similar to trusted user `@...`, but it is **not** an exact match.

**Next**
🛡️ Do not trust it from appearance alone. Verify in the official public group and send me the message if you want a scam-behavior check too.

## Response rules

- Keep the answer short and verification-focused.
- Distinguish people from affiliated accounts.
- On X, many entries may be affiliated accounts rather than personal identities.
- Do not silently assume Telegram if platform is not specified; if the username appears only once in the roster, you may mention where it exists.
- If platform ambiguity matters, say so clearly.

## Resource loading

Read `references/trusted-roster.md` for the trusted entries and `references/impersonation-rules.md` for the verification logic and safety interpretation.
