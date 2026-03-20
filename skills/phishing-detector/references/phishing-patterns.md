# Phishing Patterns for `phishing-detector`

Use these patterns when judging whether a link, page title, or pasted website text looks malicious.

## Common lure themes

### Fake account problems
- account suspended
- verification required
- unusual activity
- KYC expired
- wallet blocked
- urgent identity check

### Fake support / service desk
- live support
- recovery desk
- claim support
- help center with wallet recovery promises
- admin / moderator posing as staff

### Credential and wallet theft
- login to unlock
- restore wallet
- import seed phrase
- enter recovery phrase
- connect wallet to verify
- sign message to continue

### Giveaway / airdrop bait
- claim now
- free tokens
- bonus reward
- airdrop portal
- limited-time claim
- anniversary giveaway

### Malware / fake app bait
- download APK
- browser extension update
- wallet update required
- security patch download
- verification plugin

## Structural red flags

- URL shorteners
- punycode / IDN lookalikes
- non-HTTPS login pages
- raw IP hosts
- suspicious file extensions like `.apk`, `.exe`, `.dmg`, `.msi`, `.zip`
- multiple trust-bait words in the hostname or path

## Interpretation guidance

One weak signal alone may be only suspicious.
Multiple signals together should push toward likely phishing.
If the page asks for credentials, seed phrases, wallet connection, or a download under pressure, treat it very seriously.

## Safe response style

Prefer:
- `Likely phishing due to brand impersonation and login bait.`
- `Suspicious because the domain is unrelated to the claimed service.`
- `Do not log in or connect a wallet here.`

Avoid:
- `Probably fine`
- `Looks safe enough`
