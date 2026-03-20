---
name: incident-response
description: Triage and respond to suspected compromise, phishing exposure, wallet-drain risk, fake support incidents, malware downloads, exchange account compromise, API key abuse, or other security incidents. Use when a user says they clicked a suspicious link, entered credentials, connected a wallet, signed or approved something, installed a suspicious app/APK/extension, lost access, saw suspicious account activity, or needs urgent next-step containment advice.
---

# Incident Response

Use this skill to guide a user through security containment after a suspected incident. Do not act like a static checklist generator. Use the skill internally to classify the incident, estimate urgency, ask only the minimum follow-up questions, and then give tailored advice in natural language.

Read the relevant reference file only after you know the incident type.

## Core principle

Be adaptive, not canned.

The skill provides structure for triage. Your reply to the user should still feel human, focused, and situation-aware.

## Workflow

### 1. Identify the incident type

Classify the situation into one or more of these buckets:
- suspicious link clicked
- credentials entered
- Binance or exchange account compromise
- wallet connected / signed / approved
- malware / fake APK / fake extension installed
- API key exposure or abuse
- fake support / impersonator / social-engineering incident

Prefer running `python3 skills/incident-response/scripts/classify_incident.py "<user text>" --json` for deterministic first-pass triage when useful.

### 2. Estimate urgency

Use these urgency levels:
- **Critical**: funds, credentials, sessions, device trust, or recovery channels may already be compromised
- **High**: risky interaction happened and could quickly escalate
- **Precautionary**: suspicious exposure but no sensitive action confirmed yet

### 3. Ask only the minimum needed

Only ask follow-up questions that materially change the next step.

Examples:
- Did you only click, or did you also log in?
- Did you enter your password, 2FA code, or email credentials?
- Did you connect a wallet, sign a message, or approve a token?
- Did anything download or install?
- Are funds moving right now?
- Is your email tied to the affected exchange account?

If the situation is clearly critical, start containment advice first and ask finer questions second.

### 4. Prioritize containment before explanation

Lead with what the user should do right now, not theory.

Order of priority:
1. stop further exposure
2. secure recovery channels (often email first)
3. secure primary accounts or wallets
4. revoke risky access / approvals / sessions / API keys
5. inspect damage and preserve evidence if helpful

### 5. Tailor by incident type

After classification, read only the relevant reference:
- `references/exchange-response.md`
- `references/wallet-response.md`
- `references/malware-response.md`
- `references/social-scam-response.md`

## Response rules

- Do not dump every possible step.
- Give only the branch that fits the current situation.
- Keep the first reply short and urgent-action oriented.
- Expand only if the user wants help with the next step.
- If the user seems panicked, be calm and prioritizing.
- If the user already lost funds, do not promise recovery.
- Never suggest entering seed phrases into recovery tools or unknown sites.

## Output style

Prefer this pattern:

🚨 **Incident Response**

⚠️ **Incident:** ...
⏱️ **Urgency:** Critical / High / Precautionary

ℹ️ **Do this now**

• ...
• ...
• ...

📌 **Important**

• ...
• ...

**Next**
🛡️ Tell me what exactly happened, what you entered/shared, and whether anything was installed, signed, approved, or funds moved — then I’ll narrow the response.

Do not force this exact format if a more natural reply is better. Use it as a fallback shape, not a rigid template.

## Branching guidance

### If only a link was clicked
- focus on whether credentials were entered or anything downloaded
- if nothing else happened, keep advice lighter and more observational

### If credentials were entered
- prioritize email and exchange account security immediately
- assume urgency increases if the same password is reused

### If wallet was connected or approvals were granted
- prioritize isolation, fund movement from a safe device, and approval review
- distinguish message signing from token approval when possible

### If malware/app install is suspected
- do not trust the infected device for account recovery if avoidable
- advise password changes from a clean device

### If fake support / impersonator interaction occurred
- find out exactly what was shared: nothing, screenshots, code, password, seed phrase, remote access, funds

## Resource loading

Read only the reference that matches the incident branch. Avoid loading all references unless the case genuinely spans multiple incident types.
