---
name: social-scam-detector
description: Detect social-engineering scams in DMs, group chats, support messages, admin/mod/angel impersonation attempts, recovery scams, OTC approaches, fake insider opportunities, and manipulative crypto messages. Use when a user pastes a message, chat, announcement, or story and asks whether it is a scam, legit, suspicious, fake support, fake admin, or safe to trust.
---

# Social Scam Detector

Use this skill to judge whether a person, message, or social approach is likely trying to scam the user. This is a broad human-scam detector, not only a Binance impersonation checker.

Do not act like a rigid template engine. Use the skill internally to classify the scam pattern, explain the strongest red flags, and give a clean next-step recommendation.

Read only the relevant reference file after you know the likely scam pattern.

## Workflow

### 1. Accept flexible input

Accept any of these:
- pasted DM text
- copied group messages
- suspicious announcements
- a user’s summary of what someone said
- usernames/handles plus context
- screenshot text pasted manually

If the user provides too little information, ask for the actual message or a summary of what the person asked them to do.

### 2. Classify the approach

Map the message into one or more of these buckets:
- fake support / fake staff
- fake admin / mod / angel / community helper
- recovery scam
- OTC or private-deal scam
- investment / profit / insider lure
- seed phrase / password / code harvesting
- wallet-connect or approval bait
- malware / APK / extension bait
- romance / trust-building / pig-butchering pattern

Prefer running `python3 skills/social-scam-detector/scripts/classify_social_scam.py "<message>" --json` for deterministic first-pass triage when useful.

### 3. Estimate risk

Use:
- **Likely scam**
- **Suspicious**
- **Inconclusive**
- **Low concern**

If someone asks for money, seed phrase, password, 2FA, QR login, remote access, or wallet connection under pressure, treat that very seriously.

### 4. Explain the red flags

Focus on the top 2-4 reasons, such as:
- false authority
- urgency
- exclusivity
- recovery promises
- pressure to move to DM
- pressure to act privately
- request for credentials, codes, or wallet access
- request to install software or click a link
- emotional manipulation or trust-building

### 5. Give the next safe action

Examples:
- do not reply
- do not send money
- do not connect wallet
- do not share seed phrase, password, 2FA, or QR login
- block/report the sender
- verify through official channels only

## Response format

Prefer this style:

🕵️ **Social Scam Check**

🎯 **Focus:** ...
⏱️ **Risk:** Likely scam / Suspicious / Inconclusive / Low concern

ℹ️ **What stands out**

• ...
• ...
• ...

📌 **Important**

• ...
• ...

**Next**
🛡️ ...

Keep it compact unless the user asks for more detail.

## Response rules

- Be direct and protective.
- Do not moralize or shame the user.
- Default to the clearest scam explanation first.
- Do not overcomplicate obvious scam patterns.
- If the user already shared something sensitive, shift toward containment advice and mention incident-response if needed.
- If the case is ambiguous, explain what would decide it.

## Resource loading

Read only the relevant reference file based on the scam type:
- `references/fake-support.md`
- `references/impersonator-patterns.md`
- `references/recovery-scams.md`
- `references/manipulation-signals.md`
