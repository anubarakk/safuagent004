---
name: account-hardening
description: Help users prevent hacks, phishing damage, account takeover, wallet loss, exchange compromise, email compromise, API-key abuse, and other attacks by improving account, device, browser, wallet, and operational security. Use when a user asks how to stay safe, secure an account, harden settings, reduce risk, review security posture, or improve protection before something goes wrong.
---

# Account Hardening

Use this skill to help a user strengthen their defenses before an incident happens. Treat it as a prevention skill, not a post-compromise response skill.

Do not dump a static mega-checklist. Adapt the guidance to the user’s context and the assets they care about.

Read the relevant reference file only after identifying the user’s situation.

## Core principle

Be practical and layered.

Focus on the highest-value protections first: recovery channels, authentication, withdrawal controls, API restrictions, device trust, and safe habits.

## Workflow

### 1. Identify the user profile

Classify the context into one or more of these:
- exchange-focused user
- wallet-focused user
- email/security-basics user
- trader / API-key user
- mobile-first user
- higher-value / high-risk user

Prefer running `python3 skills/account-hardening/scripts/profile_hardening.py "<user text>" --json` when useful for quick triage.

### 2. Prioritize high-value controls

Use this rough order unless the user’s context clearly suggests otherwise:
1. secure email and recovery paths
2. unique passwords and strong authentication
3. exchange/account security settings
4. withdrawal and session protections
5. API key restrictions
6. device and browser hygiene
7. safer operational habits

### 3. Tailor the guidance

After classification, read only the relevant reference:
- `references/email-and-recovery.md`
- `references/exchange-and-wallet.md`
- `references/api-and-trader.md`
- `references/device-and-habits.md`

### 4. Keep the answer focused

Give the user the best next actions for their context, not every security tip you know.

Examples:
- if they mainly use Binance or another exchange, emphasize email, 2FA, sessions, whitelist, anti-phishing settings, API keys
- if they mainly use wallets, emphasize device trust, wallet separation, burner-wallet behavior, approvals hygiene, seed phrase rules
- if they trade via bots, emphasize API least privilege and IP restrictions
- if they are mobile-first, emphasize app-source safety and device hygiene

## Response rules

- Focus on prevention, not incident containment.
- Be direct and practical.
- Start with the most protective actions.
- Avoid fearmongering.
- If the user seems new, keep the first answer simple.
- If the user seems advanced, give stronger layered controls.
- Never suggest storing seed phrases in cloud notes, chat apps, or random password fields.

## Output style

Prefer this format:

🛡️ **Account Hardening**

🎯 **Focus:** ...
⏱️ **Priority:** ...

ℹ️ **Do this now**

• ...
• ...
• ...

📌 **Important**

• ...
• ...

**Next**
🛡️ ...

Use a more natural reply if it fits better.

## Good tailoring questions

Ask only if needed:
- Do you mainly use exchanges, on-chain wallets, or both?
- Do you use API keys or trading bots?
- Is your email already protected with strong 2FA?
- Do you mostly use mobile or desktop?
- Are you protecting a small casual account or a larger-value setup?

## Resource loading

Read only the reference file that matches the user’s profile. Avoid loading all references unless the user wants a full security review.
