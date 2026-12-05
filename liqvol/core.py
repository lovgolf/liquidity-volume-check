"""Liquidity vs 24h volume check from DexScreener's free public API. Read-only GET requests only."""
import json
import urllib.error
import urllib.request
from dataclasses import dataclass
from typing import List, Optional

TOKENS_URL = "https://api.dexscreener.com/latest/dex/tokens/{address}"
PAIR_URL = "https://api.dexscreener.com/latest/dex/pairs/{chain}/{pair}"


@dataclass
class Limits:
    ratio_high: float = 5.0     # 24h volume / liquidity above this: unusually busy
    ratio_warn: float = 20.0    # above this: possible wash volume
    ratio_extreme: float = 50.0
    min_liquidity_usd: float = 10_000.0
    big_avg_trade_share: float = 0.02  # average trade > 2% of the pool is odd for retail flow


@dataclass
class PairCheck:
    pair: str
    dex: str
    label: str
    liquidity_usd: float
    volume_24h_usd: float
    txns_24h: int
    ratio: Optional[float]
    avg_trade_usd: Optional[float]
    level: str
    notes: List[str]
    url: str = ""


def _f(x) -> float:
    try:
        return float(x)
    except (TypeError, ValueError):
        return 0.0


def _get(url: str, timeout: float = 20.0) -> dict:
    req = urllib.request.Request(url, headers={"User-Agent": "liquidity-volume-check/0.1 (read-only)"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.loads(r.read().decode("utf-8"))
    except (urllib.error.URLError, TimeoutError, ValueError, OSError) as exc:
        return {"_error": str(exc)}


def fetch_token_pairs(address: str) -> dict:
    return _get(TOKENS_URL.format(address=address))


def fetch_pair(chain: str, pair: str) -> dict:
    return _get(PAIR_URL.format(chain=chain, pair=pair))


def check_pair(p: dict, lim: Optional[Limits] = None) -> PairCheck:
    lim = lim or Limits()
    liq = _f((p.get("liquidity") or {}).get("usd"))
    vol = _f((p.get("volume") or {}).get("h24"))
    tx = (p.get("txns") or {}).get("h24") or {}
    buys, sells = int(_f(tx.get("buys"))), int(_f(tx.get("sells")))
    n = buys + sells
    label = f"{(p.get('baseToken') or {}).get('symbol', '?')}/{(p.get('quoteToken') or {}).get('symbol', '?')}"
    notes: List[str] = []
    ratio = vol / liq if liq > 0 else None
    avg = vol / n if n else None
    if ratio is None:
        level = "n/a"
        notes.append("no liquidity figure from DexScreener, so the ratio cannot be computed")
    elif ratio > lim.ratio_extreme:
        level = "warn"
        notes.append(f"volume is {ratio:.0f}x the pool: very likely recycled (wash) or bot volume")
    elif ratio > lim.ratio_warn:
        level = "warn"
        notes.append(f"volume is {ratio:.0f}x the pool: possible wash volume")
    elif ratio > lim.ratio_high:
        level = "note"
        notes.append(f"busy pool ({ratio:.1f}x): can be real hype, can be bots")
    else:
        level = "ok"
    if 0 < liq < lim.min_liquidity_usd:
        level = "warn"
        notes.append(f"thin pool (${liq:,.0f}): hard to sell without moving the price")
    if avg and liq and avg > lim.big_avg_trade_share * liq:
        notes.append(f"average trade ${avg:,.0f} is {100 * avg / liq:.1f}% of the pool: few large trades, not a crowd")
    if n and min(buys, sells) / n < 0.2:
        notes.append(f"lopsided flow: {buys} buys vs {sells} sells")
    return PairCheck(p.get("pairAddress", "?"), p.get("dexId", "?"), label, round(liq, 2), round(vol, 2), n,
                     round(ratio, 2) if ratio is not None else None, round(avg, 2) if avg else None, level, notes,
                     p.get("url", ""))


def check_token(address: str, chain: str = "solana", top: int = 5, lim: Optional[Limits] = None,
                data: Optional[dict] = None) -> dict:
    """Check the `top` most liquid pairs where `address` is the BASE token on `chain`."""
    data = data if data is not None else fetch_token_pairs(address)
    if "_error" in data:
        return {"address": address, "error": data["_error"], "pairs": []}
    pairs = [p for p in data.get("pairs") or []
             if p.get("chainId") == chain and (p.get("baseToken") or {}).get("address") == address]
    pairs.sort(key=lambda p: _f((p.get("liquidity") or {}).get("usd")), reverse=True)
    checks = [check_pair(p, lim) for p in pairs[:top]]
    liq = sum(_f((p.get("liquidity") or {}).get("usd")) for p in pairs)
    vol = sum(_f((p.get("volume") or {}).get("h24")) for p in pairs)
    return {"address": address, "chain": chain, "pairs_found": len(pairs),
            "total_liquidity_usd": round(liq, 2), "total_volume_24h_usd": round(vol, 2),
            "total_ratio": round(vol / liq, 2) if liq else None, "pairs": [c.__dict__ for c in checks]}
