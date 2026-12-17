"""Artificial factor model. Contains no market observations."""
import numpy as np
import pandas as pd

if __name__ == "__main__":
    rng = np.random.default_rng(410)
    dates = pd.bdate_range("2020-01-01", periods=1513)
    z = rng.standard_normal((1512, 7))
    z[570:630] *= 2
    z[580:588, 0] -= 1.4
    market = z[:, 0] * .009 + .00028
    assets = (market[:, None] * [1.2, .85, .65, -.1, .1, .4]
              + z[:, 1:] * [.009, .007, .006, .003, .009, .005]
              + [.00008, .00012, .00009, .00017, .0002, .00014])
    levels = 100 * np.exp(np.vstack([np.zeros(7), np.c_[assets, market]]).cumsum(axis=0))
    pd.DataFrame(levels, dates, columns="Growth Value Quality Bonds Gold RealEstate Market".split()).to_csv(
        "synthetic.csv", index_label="Date", float_format="%.8f", lineterminator="\n")
