![banner](assets/banner.png)

# liquidity-volume-check

[![tests](https://github.com/lovgolf/liquidity-volume-check/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/lovgolf/liquidity-volume-check/actions/workflows/tests.yml) ![license: MIT](https://img.shields.io/badge/license-MIT-blue.svg)

A pool with $20k of liquidity and $5M of daily volume is not a crowd of buyers. It is usually the same money going
round and round (wash trading) or bots. This tool pulls **liquidity** and **24h volume** for a token's pairs from
[DexScreener's free API](https://docs.dexscreener.com/api/reference) and flags:

- **volume / liquidity ratio**: over 5x "busy", over 20x "possible wash volume", over 50x "very likely recycled"
- **thin pools** under $10k
- **average trade size** that is a big share of the pool (a few large trades, not many people)
- **lopsided flow** (almost all buys or all sells)

Read-only GET requests. No key, no wallet. Python standard library only.

## Quickstart

```bash
git clone https://github.com/lovgolf/liquidity-volume-check && cd liquidity-volume-check && python -m liqvol DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263
```

```bash
python -m liqvol <TOKEN_ADDRESS> --top 5            # most liquid pairs for a token
python -m liqvol --pair <PAIR_ADDRESS>              # one pair
python -m liqvol <TOKEN_ADDRESS> --chain base       # other DexScreener chains work too
python -m liqvol <TOKEN_ADDRESS> --json
python -m unittest discover -s tests -v
```

## Real output

BONK and JUP, run on 05 Dec 2026 10:48 IST. Live numbers change all the time.

```text
DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263 on solana: 30 pairs, total liquidity $622,322, 24h volume $1,203,462 (1.9x)
Top 3 pairs by liquidity:
  [ ok ] Bonk/USDC      meteora        liq $      176,268  vol24h $      223,433  vol/liq    1.3x  trades 2,261
  [ ok ] Bonk/SOL       orca           liq $      172,924  vol24h $      809,680  vol/liq    4.7x  trades 22,141
  [ ok ] Bonk/SOL       orca           liq $       75,474  vol24h $        1,989  vol/liq    0.0x  trades 320

A high ratio is a reason to dig deeper, not proof of wash trading. Not financial advice.
```

```text
JUPyiwrYJFskUPiHa7hkeR8VUtAeFoSYbKedZNsDvCN on solana: 30 pairs, total liquidity $2,467,777, 24h volume $12,591,696 (5.1x)
Top 3 pairs by liquidity:
  [ ok ] JUP/SOL        meteora        liq $    1,340,079  vol24h $    4,094,965  vol/liq    3.1x  trades 3,185
  [note] JUP/SOL        orca           liq $      386,861  vol24h $    3,596,837  vol/liq    9.3x  trades 28,403
           - busy pool (9.3x): can be real hype, can be bots
  [ ok ] JUP/USDC       meteora        liq $      173,202  vol24h $      623,179  vol/liq    3.6x  trades 2,661

A high ratio is a reason to dig deeper, not proof of wash trading. Not financial advice.
```

## Limits

- A high ratio is a **reason to dig deeper, not proof**. New launches, big news days and arbitrage bots can all make
  real volume many times the pool size.
- DexScreener's free endpoint returns at most 30 pairs per token and can be delayed, rate-limited or wrong.
- Volume figures include bot and MEV trades; DexScreener does not expose unique traders through this endpoint.
- The thresholds (5x / 20x / 50x, $10k) are simple starting points, not tuned or proven. Change them in `Limits`.

## Disclaimer

For education and research only. **Not financial advice.** No profit is promised or implied.

## More free tools

Read-only research tools from the same author. None of them trade, sign or need a wallet.

- [solana-token-safety-check](https://github.com/lovgolf/solana-token-safety-check): mint/freeze authority, transfer fee, LP locked %, top holders for any Solana token
- [trading-repo-safety-scanner](https://github.com/lovgolf/trading-repo-safety-scanner): scan a "free trading bot" repo for key-stealing code before you run it
- [backtest-fee-reality-check](https://github.com/lovgolf/backtest-fee-reality-check): see how fees and slippage turn a "winning" backtest into a loser
- [lookahead-bias-checker](https://github.com/lovgolf/lookahead-bias-checker): find backtests that secretly use tomorrow's price
- [awesome-solana-token-safety](https://github.com/lovgolf/awesome-solana-token-safety): free checks to run before buying a Solana token, and their limits
- [solana-copytrade-wallet-grader](https://github.com/lovgolf/solana-copytrade-wallet-grader): grade whether copying a Solana wallet would still pay when you arrive late
- [solana-rugcheck-toolkit](https://github.com/lovgolf/solana-rugcheck-toolkit) · [honest-crypto-backtester](https://github.com/lovgolf/honest-crypto-backtester) · [paper-trading-bot-template](https://github.com/lovgolf/paper-trading-bot-template) · [crypto-trading-research-notes](https://github.com/lovgolf/crypto-trading-research-notes)

## License

MIT, see [LICENSE](LICENSE).
