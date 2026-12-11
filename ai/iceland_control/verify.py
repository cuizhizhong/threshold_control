"""Reproduce published Xi'an table and check the generated Iceland outputs."""
from pathlib import Path
import json
import numpy as np
import pandas as pd
from ice_threshold import simulate_threshold

out = Path(__file__).resolve().parent / "results"
n = 13_163_000
i0 = 0.00100659188867187
xian = {"contact_only": (221.34, 621.97), "q_only": (82.12, 170.63), "optimal": (76.62, 218.10)}
for strategy, (cost, duration) in xian.items():
    r = simulate_threshold(n, .1498, .2953, 12.8872, .3230, n-i0, i0,
                           .001*n, strategy=strategy, horizon=40)
    assert np.allclose([r["J_end"], r["t2"] - r["t1"]], [cost, duration], rtol=0, atol=.006)
    print(f"Xi'an {strategy}: J={r['J_end']:.4f}, duration={r['t2']-r['t1']:.4f}")

f = pd.read_csv(out / "scenarios.csv")
for scenario, window in (("main",91), ("wave_start",77)):
    one = f[f.scenario==scenario].set_index("strategy")
    path = pd.read_csv(out / ("curves.csv" if scenario=="main" else "wave_start_curves.csv"))
    end = path.loc[path.t==window].set_index("strategy").reindex(one.index)
    assert np.allclose(end["cumulative"], one["cases_window"])
    assert np.allclose(end["J"], one["J_window"])
    assert np.allclose(end["I"], one["I_at_window_end"])
d = pd.read_csv(out / "daily.csv")
assert len(d)==91
assert np.allclose(d[["community_fit","quarantine_fit"]].sum(),[1191,1806])
assert np.isclose(d["J_day"].sum(), f.query("scenario=='main' and strategy=='historical'")['J_window'].iloc[0])
assert json.loads((out / "checks.json").read_text())["max_daily_forward_count_error"]<1.e-4
print("Iceland forward integrations, channel totals, and endpoints passed.")
