# Wallet Response

Use for malicious dApp exposure, wallet connection, approvals, signatures, or suspected drain risk.

## Priorities

1. stop further interaction with the malicious site or dApp
2. assess whether approvals or signatures were given
3. move remaining assets if the wallet is still safe enough to act from a clean environment
4. revoke risky approvals where possible
5. separate compromised and clean wallets

## Key distinctions

### Connected only
Risk is lower, but still confirm:
- did the user sign anything?
- did they approve any token or spending request?

### Signed message
Risk varies. Some signatures can enable off-chain abuse or marketplace actions.
Ask what was signed if known.

### Approved token spend / Permit
This is more serious. Advise reviewing and revoking approvals quickly.

### Funds already moving / drained
Treat as critical. Focus on preserving remaining assets, not recovery promises.

## High-priority actions

- stop using the exposed wallet on the malicious site
- move remaining funds to a clean wallet if safe and feasible
- revoke approvals using a trusted revoke tool or explorer
- review recent transactions and allowances
- avoid reusing the compromised wallet for meaningful storage

## Warnings

- do not paste seed phrases into “recovery” sites
- do not assume a simple disconnect fixes approvals
- a wallet that interacted with a malicious dApp may remain risky even after one transaction ends
