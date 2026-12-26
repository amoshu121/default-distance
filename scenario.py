"""Print a sensitivity grid for a fictional balance sheet."""
from argparse import ArgumentParser
from dtd_service.model import calculate, CalculationError


def grid(equity, sigma):
    print("DTD by equity (rows) and asset volatility (columns)")
    sigmas = [sigma * factor for factor in (0.6, 0.8, 1, 1.2, 1.4)]
    print("Equity  " + "".join(f"{v:10.1%}" for v in sigmas))
    for f in (0.6, 0.8, 1, 1.2, 1.4):
        e = equity * f
        row = [calculate(e, 60, 40, 120, 3, v, 0.5) for v in sigmas]
        print(f"{e:7.1f} " + "".join(f"{x.dtd:10.3f}" for x in row))


if __name__ == "__main__":
    parser = ArgumentParser()
    parser.add_argument("--equity", type=float, default=45)
    parser.add_argument("--sigma", type=float, default=0.25)
    opts = parser.parse_args()
    try:
        grid(opts.equity, opts.sigma)
    except CalculationError as exc:
        parser.error(str(exc))
