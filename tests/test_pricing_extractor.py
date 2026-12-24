import unittest

from core.pricing_extractor import extract_pricing


class TestPricingIntegration(unittest.TestCase):
    def test_extracts_pricing(self):
        html = "<html><body><h2>Free</h2><p>$0/mo</p><h2>Pro</h2><p>$29/mo</p></body></html>"
        r = extract_pricing("https://example.com/pricing", fetch_fn=lambda u, t=10: (200, html))
        self.assertEqual(r["minPrice"], 29.0)
        self.assertTrue(r["hasFreeTier"])
        self.assertTrue(len(r["pricingHash"]) == 16)


if __name__ == "__main__":
    unittest.main()
