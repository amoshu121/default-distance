import unittest
from dtd_service.model import calculate, equity_value, CalculationError


class TestSolver(unittest.TestCase):
    def test_round_trip(self):
        for value in [45, 90, 180]:
            equity = equity_value(value, 90, .03, .25)
            result = calculate(equity, 60, 40, 120, 3, .25, .5)
            self.assertAlmostEqual(result.asset_value, value, places=6)
            self.assertAlmostEqual(result.threshold, 90)

    def test_scale(self):
        values = [calculate(45*s, 60*s, 40*s, 120*s, 3, .25, .5).dtd
                  for s in (1e-6, 1, 1e6)]
        self.assertLess(max(values) - min(values), 1e-8)

    def test_validation(self):
        for sigma, weight in [(0, .5), (.25, 2), (float("nan"), .5)]:
            with self.assertRaises(CalculationError):
                calculate(45, 60, 40, 120, 3, sigma, weight)

    def test_convergence_limit(self):
        with self.assertRaises(CalculationError):
            calculate(45, 60, 40, 120, 3, .25, .5, max_iterations=1)
