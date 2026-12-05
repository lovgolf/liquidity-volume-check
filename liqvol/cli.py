"""liqvol <token address> [--chain solana] [--top 5] [--json]  |  liqvol --pair <pair address>"""
import argparse
import json
import sys

from .core import check_pair, check_token, fetch_pair

ICON = {"ok": "[ ok ]", "note": "[note]", "warn": "[WARN]", "n/a": "[ n/a]"}


def _line(c: dict) -> str:
    r = f"{c['ratio']:.1f}x" if c["ratio"] is not None else "n/a"
    s = (f"  {ICON[c['level']]} {c['label']:<14} {c['dex']:<14} liq ${c['liquidity_usd']:>13,.0f}  "
         f"vol24h ${c['volume_24h_usd']:>13,.0f}  vol/liq {r:>7}  trades {c['txns_24h']:,}")
    return s + "".join(f"\n           - {n}" for n in c["notes"])


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="liqvol", description="Liquidity vs 24h volume (wash-volume warning).")
    ap.add_argument("address", nargs="?", help="token address (checks its most liquid pairs)")
    ap.add_argument("--pair", help="check one pair address instead")
    ap.add_argument("--chain", default="solana")
    ap.add_argument("--top", type=int, default=5)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    if a.pair:
        d = fetch_pair(a.chain, a.pair)
        ps = d.get("pairs") or ([d["pair"]] if d.get("pair") else [])
        if not ps:
            print(f"no data: {d.get('_error', 'pair not found')}")
            return 1
        c = check_pair(ps[0]).__dict__
        print(json.dumps(c, indent=2) if a.json else _line(c))
        return 0
    if not a.address:
        ap.error("give a token address or --pair")
    res = check_token(a.address, a.chain, a.top)
    if a.json:
        print(json.dumps(res, indent=2))
        return 0
    if res.get("error"):
        print(f"DexScreener error: {res['error']}")
        return 1
    if not res["pairs"]:
        print("No pairs found for this token on", a.chain)
        return 1
    tr = f"{res['total_ratio']:.1f}x" if res["total_ratio"] is not None else "n/a"
    print(f"{a.address} on {a.chain}: {res['pairs_found']} pairs, total liquidity ${res['total_liquidity_usd']:,.0f}, "
          f"24h volume ${res['total_volume_24h_usd']:,.0f} ({tr})\nTop {len(res['pairs'])} pairs by liquidity:")
    for c in res["pairs"]:
        print(_line(c))
    print("\nA high ratio is a reason to dig deeper, not proof of wash trading. Not financial advice.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
