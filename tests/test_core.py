import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from liqvol import check_pair, check_token  # noqa: E402


def pair(liq, vol, buys=50, sells=50, base="T", chain="solana", addr="p"):
    return {"chainId": chain, "pairAddress": addr, "dexId": "dex", "baseToken": {"address": base, "symbol": "T"},
            "quoteToken": {"symbol": "SOL"}, "liquidity": {"usd": liq}, "volume": {"h24": vol},
            "txns": {"h24": {"buys": buys, "sells": sells}}}


class Pairs(unittest.TestCase):
    def test_levels(self):
        self.assertEqual(check_pair(pair(100_000, 200_000)).level, "ok")
        self.assertEqual(check_pair(pair(100_000, 1_000_000)).level, "note")
        self.assertEqual(check_pair(pair(100_000, 3_000_000)).level, "warn")
        self.assertIn("very likely", check_pair(pair(100_000, 9_000_000)).notes[0])

    def test_thin_pool(self):
        c = check_pair(pair(2_000, 1_000))
        self.assertEqual(c.level, "warn")
        self.assertTrue(any("thin pool" in n for n in c.notes))

    def test_no_liquidity(self):
        self.assertEqual(check_pair(pair(0, 1_000)).level, "n/a")

    def test_big_trades_and_lopsided(self):
        c = check_pair(pair(100_000, 300_000, buys=9, sells=1))
        self.assertTrue(any("average trade" in n for n in c.notes))
        self.assertTrue(any("lopsided" in n for n in c.notes))


class Token(unittest.TestCase):
    def test_filters_and_sorts(self):
        data = {"pairs": [pair(10_000, 10, addr="small"), pair(90_000, 10, addr="big"),
                          pair(1e9, 10, chain="ethereum", addr="eth"), pair(1e9, 10, base="OTHER", addr="quote")]}
        res = check_token("T", data=data)
        self.assertEqual(res["pairs_found"], 2)
        self.assertEqual(res["pairs"][0]["pair"], "big")
        self.assertEqual(res["total_liquidity_usd"], 100_000)

    def test_error(self):
        self.assertIn("error", check_token("T", data={"_error": "timeout"}))


if __name__ == "__main__":
    unittest.main()
