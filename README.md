# Default Distance

Recover the implied value of assets from equity and measure the distance to a liability threshold in units of asset volatility.

**[▶ Explore the sensitivity grid](https://amoshu121.github.io/default-distance/)**　 · 　[Quick start](#run-a-sensitivity-grid)　 · 　[Solver](dtd_service/model.py)　 · 　[Checks](https://github.com/amoshu121/default-distance/actions/workflows/checks.yml)

[![Five by five matrix of distance to default by volatility and equity at a three percent rate](docs/preview.png)](https://amoshu121.github.io/default-distance/)

*The browser displays 150 solutions from the Python bisection solver across six interest rates. All inputs are fictional.*

### Read one row

At a 3% rate and equity of 45, raising volatility from 15% to 35% lowers the distance from **2.570** to **1.050**. Switch the interest rate to see how the implied asset value changes the result.

## Run a sensitivity grid

Python 3.10 or later is sufficient. All inputs in the example are fictional.

```sh
python scenario.py --equity 45 --sigma 0.25
python -m unittest -v
```

| Equity / volatility | 15% | 25% | 35% |
| --- | ---: | ---: | ---: |
| 27 | 1.583 | 0.886 | 0.545 |
| 45 | 2.570 | 1.525 | 1.050 |
| 63 | 3.421 | 2.048 | 1.445 |

At the center of this example the liability threshold is 90. The row holds equity fixed while volatility varies. The column holds volatility fixed while equity varies.

## Numerical details

The [solver](dtd_service/model.py) uses current liabilities plus half of long-term borrowings plus a fraction of remaining liabilities. Monetary inputs share one unit. The rate is in percentage points and asset volatility is a decimal.

It divides the equity equation by the threshold before solving. The one-year exercise reports `log(assets / threshold) / sigma`. The value is a model diagnostic, not a calibrated probability. [Tests](test_model.py) check round trips, scale invariance, invalid parameters and non-convergence.

This standalone example extracts the calculation from a larger daily research service. It includes no issuer records, supplied spreadsheets or archived source responses.
