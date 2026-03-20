# Verdict Rules for `contract-checker`

Use these rules when interpreting provider output or the helper script report.

## Verdict ladder

### Avoid
Use **Avoid** when any of these appear with credible provider support:
- honeypot confirmation
- cannot sell / cannot sell all
- blacklist or owner-can-change-balance style controls
- explicit critical scam flags
- taxes above 10%

### High caution
Use **High caution** when:
- proxy or upgradeability risk appears
- code is not open source / not verified
- fee, anti-whale, pause, whitelist, mint, or ownership controls are present
- liquidity is thin
- providers disagree or coverage is partial but still informative

### Inconclusive
Use **Inconclusive** when:
- no provider returns usable data
- only one weak or partial source responds
- the chain is unsupported
- the result lacks enough detail to say more than “unknown”

### No major red flags found
Use only when:
- at least two providers return usable data
- no critical avoid conditions are hit
- no meaningful caution findings are present

Even then, phrase it as:
- `No major red flags found in the checks performed`

Never reduce this to `safe`.

## Confidence handling

Treat confidence as lower when:
- fewer than two sources respond
- simulation fails
- key fields are missing
- provider outputs contradict each other

## Communication style

Be crisp, protective, and plain-English.
Lead with the verdict when a result exists.
Use light emoji to improve readability.
Default to:
- 1 line for chain + contract
- 1 line for verdict
- 2-4 short findings
- 1 line for limits if needed
- 1 line for next safe action

If chain is missing:
- ask for chain first
- if the user does not know, say you will try supported-chain detection
- if detection finds one strong match, say so explicitly
- if detection is ambiguous, ask for confirmation instead of guessing

Expand only when the user asks for details or raw output.
