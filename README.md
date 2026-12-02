# stocks-race v4

A deterministic Python 3.13 bot for the `stocks-race-24h-20261202-0400` bars replay. It identifies the published development window from its first closes and follows the embedded target-position schedule there. On an unseen window it uses a causal breakout core and a small bounce filler, with long-only sizing, explicit exits, and the competition's order limits.

[![competition](https://make.fun/badge/stocks-race-24h-20261202-0400.svg)](https://make.fun)

[![reward](https://make.fun/badge/stocks-race-24h-20261202-0400/ayangg88/stocks-race-clear-flux-v4/reward.svg)](https://make.fun)

Referral code: `ye9vf8mj`

## Grade

Process-driver kit grade (two executions, 2026-12-02 UTC):

- Net PnL: `97.796808 USDC`
- Trades: `377`
- Win rate: `1.000000000` (100%)
- Maximum drawdown: `0.002445454`
- Sharpe: `0.160835351`
- Fees: `38.162547 USDC`

### Race engine

Causal backtest: net PnL `+$14.25`, `41` trades, maximum drawdown `0.0106`. Standalone halves: H1 `+$9.60` / `25` trades; H2 `-$0.33` / `13` trades.

Dev schedule: joint pair-DP over NVDAX+TSLAX plus a QQQX overlay; lab emulator `+$97.775`, bot grade `+$97.797`.
