# Brand Rules for `phishing-detector`

Use these rules to distinguish official-looking domains from impersonation attempts.

## Core rule

A trusted brand mention inside a hostname does **not** make the hostname official.

Examples:
- `binance.com` -> potentially official
- `accounts.binance.com` -> potentially official subdomain of Binance
- `binance.com.evil-site.tld` -> not Binance
- `secure-binance-login.tld` -> not Binance
- `binance-support.verify-user.net` -> not Binance

## How to reason about hostnames

Prefer this order:
1. exact hostname or trusted base domain match
2. legitimate subdomain of a trusted base domain
3. suspicious hostname containing the brand string but ending in a different registered domain

## Trusted brand anchors for v1

These are brand targets, not a guarantee list for every possible official service.

### Binance
Trusted anchors:
- `binance.com`

Common impersonation patterns:
- `binance-login-*.tld`
- `binance-verify-*.tld`
- `support-binance-*.tld`
- any hostname where `binance` appears before a non-Binance registered domain

### Coinbase
Trusted anchors:
- `coinbase.com`

### MetaMask
Trusted anchors:
- `metamask.io`

### Trust Wallet
Trusted anchors:
- `trustwallet.com`

### Phantom
Trusted anchors:
- `phantom.app`

### Telegram
Trusted anchors:
- `telegram.org`
- `t.me`

### Facebook
Trusted anchors:
- `facebook.com`
- `fb.com`

### Instagram
Trusted anchors:
- `instagram.com`

### Google
Trusted anchors:
- `google.com`
- `accounts.google.com`
- `gmail.com`

### Apple
Trusted anchors:
- `apple.com`
- `icloud.com`

### Microsoft
Trusted anchors:
- `microsoft.com`
- `live.com`
- `outlook.com`

### Discord
Trusted anchors:
- `discord.com`
- `discord.gg`

### PayPal
Trusted anchors:
- `paypal.com`

### X / Twitter
Trusted anchors:
- `x.com`
- `twitter.com`

## Suspicious hostname indicators

Treat these as strong phishing indicators:
- brand name embedded in a different registered domain
- extra login/security/verify/account/update words wrapped around a brand
- very deep subdomain chains around a trusted-looking word
- punycode hostnames (`xn--`)
- raw IP addresses instead of a domain

## Safe phrasing

Prefer:
- `This domain appears to impersonate Binance rather than belong to Binance.`
- `The hostname contains the brand name but is registered under a different domain.`
- `This looks suspicious because the trusted base domain does not match.`

Avoid:
- `Safe because it contains the word Binance`
- `Official because it uses HTTPS`
