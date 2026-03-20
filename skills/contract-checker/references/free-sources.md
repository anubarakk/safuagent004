# Free Sources for `contract-checker`

Use these as external, untrusted data sources. Treat their responses as signals, not proof.

## 1. Honeypot.is

Best for:
- honeypot simulation
- buy / sell / transfer tax
- liquidity snapshot
- contract open-source and proxy hints
- pair and router context

Docs observed:
- docs say API authentication is not currently required
- docs mention the API key system is not yet implemented

Common usage pattern:
- docs page: `https://docs.honeypot.is/ishoneypot`
- API pattern commonly used: `https://api.honeypot.is/v2/IsHoneypot?address=<CA>&chainID=<CHAIN_ID>`

Important response areas:
- `summary.risk`
- `summary.riskLevel`
- `honeypotResult.isHoneypot`
- `simulationSuccess`
- `simulationError`
- `simulationResult.buyTax`
- `simulationResult.sellTax`
- `simulationResult.transferTax`
- `holderAnalysis.highTaxWallets`
- `flags`
- `contractCode.openSource`
- `contractCode.isProxy`
- `pair.liquidity`

Interpretation notes:
- `simulationSuccess = false` means the result is incomplete
- `isHoneypot = false` is helpful but not a guarantee
- very low liquidity, proxy usage, or non-open-source code should increase caution

## 2. GoPlus Labs

Best for:
- token security metadata
- privilege and control flags
- creator / holder / dex context
- can-buy / can-sell and ownership-related checks

Observed no-key endpoint pattern:
- `https://api.gopluslabs.io/api/v1/token_security/<CHAIN_ID>?contract_addresses=<CA>`

Example tested successfully:
- Ethereum chain id `1`
- contract `0xdac17f958d2ee523a2206206994597c13d831ec7`

Useful fields often present:
- `buy_tax`
- `sell_tax`
- `cannot_buy`
- `cannot_sell_all`
- `can_take_back_ownership`
- `anti_whale_modifiable`
- `creator_address`
- `creator_percent`
- `is_open_source`
- `is_proxy`
- `is_mintable`
- `owner_change_balance`
- `hidden_owner`
- `selfdestruct`
- `trading_cooldown`
- `transfer_pausable`
- `is_blacklisted`
- `is_whitelisted`
- `slippage_modifiable`
- `dex`

Interpretation notes:
- field availability varies by chain and token
- string booleans like `"0"` and `"1"` are common
- missing fields should be treated as unknown, not benign

## Chain reminders

Use the chain identifiers expected by each provider. Do not assume they are identical across services.

Common EVM chain ids to keep in mind:
- Ethereum: `1`
- BSC: `56`
- Base: `8453`

If chain mapping is unclear for a provider, say the result is unsupported or partial instead of guessing.

## Synthesis rules

When combining sources:
- prefer the stricter interpretation when one provider shows a serious red flag
- call out contradictions explicitly
- if only one provider responds, label the review partial
- never call the token safe even if both providers look clean

## Safe phrasing

Prefer:
- `No major red flags found in the checks performed`
- `High caution due to partial coverage and privileged controls`
- `Avoid due to honeypot / sell restriction indicators`
- `Inconclusive because the free sources did not provide enough trustworthy coverage`

Avoid:
- `This token is safe`
- `You should buy`
- `Guaranteed legit`
