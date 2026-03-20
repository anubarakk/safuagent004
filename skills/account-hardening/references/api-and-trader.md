# API and Trader Hardening

Use for users who trade with bots, scripts, API keys, or automation.

## Priorities

1. delete unused API keys
2. minimize permissions
3. restrict by IP where possible
4. monitor activity and rotate keys when needed

## Key guidance

- do not enable withdrawal permissions unless absolutely necessary
- use separate keys for separate systems or bots
- restrict keys to trusted IPs where possible
- rotate keys after exposure, staff turnover, or environment uncertainty
- review recent key activity and unknown usage

## Warnings

- API keys are often overlooked compared with passwords and 2FA
- over-permissioned keys can cause major damage even if account login stays protected
