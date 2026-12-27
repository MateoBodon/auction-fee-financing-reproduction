"""Boundary, identity and negative controls for the Codex certificate."""
import sys
import unittest
from fractions import Fraction as F
from pathlib import Path

import n2_global as cert

H = F(1, 2)


class CertificateTests(unittest.TestCase):
    def test_polynomial_and_derivative(self):
        # Compare the expanded expression with the squared shortfall form.
        for q in (F(0), F(1, 3), F(1)):
            for L in (F(0), F(3, 5), F(12, 5), F(6)):
                for v in (F(2, 5), H, F(7, 8)):
                    def original(t):
                        d = 1 - q*t
                        return (v-1+t*t)*d*d + (L*d - t*(1+q*t))**2
                    for t in (F(0), F(3, 7), H, F(1)):
                        # The symmetric four-sample derivative is exact for quartics.
                        h = F(1, 16)
                        dp = (original(t-2*h) - 8*original(t-h)
                              + 8*original(t+h) - original(t+2*h)) / (12*h)
                        self.assertEqual(cert.quartic(q, L, v, t), (original(t), dp))

    def test_clipping_and_endpoints(self):
        self.assertEqual(cert.success(F(1), F(0), F(0)), 1)
        self.assertEqual(cert.success(F(1), F(6), F(1)), 0)
        self.assertEqual(cert.success(F(1), F(3, 2), H), F(3, 4))
        self.assertEqual(cert.success(F(1), F(7, 4), H), F(11, 16))
        self.assertEqual(cert.success(F(1), F(2), H), H)
        self.assertEqual(cert.success(F(1), F(6), H), H)

    def test_no_financing_continuous_limit(self):
        for L in (F(0), 1-F("1e-12"), F(1), 1+F("1e-12"), F(6)):
            x = min(L/2, H)
            v = 1 - min(L, 1)**2 * H
            cert.check_policy(F(0), L, x, x*x, v, {})
        with self.assertRaises(ValueError):
            cert.certify_pair_cap(F(0), F(1), H, H)  # equality fails a strict cap

    def test_reject_self_consistent_but_suboptimal_row(self):
        q, L, t = F(1), F(12, 5), F(59, 100)
        s = cert.success(q, L, t)
        self.assertGreater(s, H)
        self.assertLess(s, cert.success(q, L, F(119, 200)))
        with self.assertRaisesRegex(ValueError, "uncertified"):
            cert.check_policy(q, L, t, cert.fee(q, t), s, {})

    def test_reject_displaced_switch_on_either_side(self):
        q, x, L = F(1), F("0.706390497572754"), F("4.137197393102263")
        args = (cert.fee(q, x), H, H - cert.success(q, F(6), x))
        cert.check_switch(q, x, L, *args)
        for delta in (F("-1e-12"), F("1e-12")):
            with self.assertRaisesRegex(ValueError, "no lower witness|uncertified"):
                cert.check_switch(q, x, L + delta, *args)

    def test_reject_wrong_fixed_cutoff_interpretation(self):
        # At low leakage the fixed cutoff also preserves pair successes.
        with self.assertRaisesRegex(ValueError, "fixed cutoff"):
            cert.check_comparison(F(0), F(0), F(1), H)

    def test_rounded_switch_need_not_be_a_tie(self):
        # Binary64 values from the v1.0.0 quarter-financing crossover.
        q = F(1, 4)
        x = F.from_float(0.6179270313338336)
        L = F.from_float(1.1874788030093104)
        gain = cert.success(q, L, x) - cert.success(q, L, H)
        self.assertTrue(F("2e-16") < gain < F("3e-16"))

    def test_legacy_policy_at_rounded_switches(self):
        # Only this regression test calls the solver. The certificate does not.
        sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
        try:
            from auction import crossover2, policy2
        finally:
            sys.path.pop(0)
        for share, low, high in [(0.25, "2.20e-16", "2.21e-16"),
                                 (1.0, "-2.54e-17", "-2.53e-17")]:
            with self.subTest(share=share):
                crossing = crossover2(share)
                selected = policy2(crossing.leakage, share)
                self.assertEqual(selected, 0.5)
                q, x, L = map(F.from_float, (share, crossing.cutoff, crossing.leakage))
                gain = cert.success(q, L, x) - cert.success(q, L, F.from_float(selected))
                self.assertTrue(F(low) < gain < F(high))


if __name__ == "__main__":
    unittest.main()
