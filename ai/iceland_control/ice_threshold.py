"""Threshold counterfactuals for the no-return model in sections 2, 4 and 5.

Counts are people, t is days, and cum is incident infections in I and Iq
combined after the origin. Requires NumPy and SciPy.
"""

from math import exp, expm1, log, sqrt

import numpy as np
from scipy.integrate import quad, solve_ivp
from scipy.optimize import brentq


class RoutineOrbit:
    """Analytical phase curve parameterized by x = log(S_start / S)."""

    def __init__(self, N, beta, gamma, c0, q0, S, I):
        self.S = S
        self.I = I
        mix = beta + (1 - beta) * q0
        self.a = c0 * mix / N
        self.ratio = beta * (1 - q0) / mix
        self.rho = gamma / self.a
        self.case_ratio = beta / mix
        self.Sc = self.rho / self.ratio
        self.x_peak = max(0.0, log(S / self.Sc))
        self.peak = self.infected(self.x_peak)

    def infected(self, x):
        return self.I + self.ratio * self.S * (-expm1(-x)) - self.rho * x

    def state(self, x):
        return self.S * exp(-x), max(0.0, self.infected(x)), self.case_ratio * self.S * (-expm1(-x))

    def time_to(self, x):
        return quad(lambda z: 1 / (self.a * self.infected(z)), 0, x,
                    epsabs=1e-9, epsrel=1e-10, limit=220)[0]

    def descending_one(self):
        if self.peak <= 1:
            if self.I == 1 and self.S < self.Sc:
                return 0.0, 0.0
            return None, None
        upper = (self.I + self.ratio * self.S + 1.0) / self.rho
        x = brentq(lambda z: self.infected(z) - 1, self.x_peak, upper,
                   xtol=5e-16, rtol=1e-14)
        return self.time_to(x), self.state(x)[2]

    def history(self, duration):
        if duration <= 0:
            return lambda t: self.state(0.0)
        sol = solve_ivp(lambda t, z: [self.a * max(0, self.infected(z[0]))],
                        [0, duration], [0.0], method="DOP853",
                        dense_output=True, rtol=2e-11, atol=1e-17)
        if not sol.success:
            raise RuntimeError(sol.message)
        return lambda t: self.state(float(sol.sol(t)[0]))


def _control_product(p, b, ratio, strategy):
    """y = (S/Sc)(c/c0); by the threshold condition y lies in [1,p]."""
    if p <= 1 or strategy == "contact_only":
        return 1.0
    if strategy == "q_only":
        return p
    def stationarity(y):
        return (y**3 * (y - p) * (y + p - 2*b)
                + ratio * p**2 * (y - 1) * (-y*y + 3*y - 2*b))

    # From the paper, this weight range has a unique optimum.
    rcrit = 16 / (b + sqrt(b*b - 8*b + 8))**2
    if ratio <= rcrit:
        if stationarity(p) <= 0:
            return p
        return brentq(stationarity, 1, p, xtol=1e-14, rtol=1e-14)

    # For larger weights, account for all interior and boundary candidates.
    k = ratio * p*p
    roots = np.roots([1, -2*b, 2*b*p - p*p - k, 4*k, -(3 + 2*b)*k, 2*b*k])
    candidates = [1.0, p]
    candidates.extend(r.real for r in roots if abs(r.imag) < 1e-8 * (1 + abs(r.real))
                      and 1 < r.real < p)
    return min(candidates, key=lambda y: ((1 - y/p)**2 + ratio * (1 - 1/y)**2) / (y - b))


def simulate_threshold(N, beta, gamma, c0, q0, S0, I0, eta, strategy="optimal",
                       horizon=91.0, wc=1.0, wq=2.0, sample_times=None):
    """Compute actual phase transition times, common-window and end metrics.

    strategy is optimal, q_only, contact_only, or routine. Optional
    sample_times produce a list of {t,S,I,cum,J,c,q}. t_end solves I=1 on
    its decreasing branch; a missing crossing is returned as None.
    A below-threshold routine peak gives no activation and zero extra cost.
    """
    if strategy not in {"optimal", "q_only", "contact_only", "routine"}:
        raise ValueError("Invalid strategy")
    if not (0 < beta < 1 and gamma > 0 and c0 > 0 and 0 <= q0 < 1
            and 0 < S0 <= N and 0 < I0 and S0 + I0 <= N + 1e-8 * N
            and eta > 1 and wc > 0 and wq > 0 and horizon >= 0):
        raise ValueError("Invalid initial state or parameters")
    if strategy != "routine" and I0 > eta:
        raise ValueError("Threshold already exceeded at the origin")
    times = [] if sample_times is None else [float(v) for v in sample_times]
    if any(v < 0 or not np.isfinite(v) for v in [horizon, *times]):
        raise ValueError("horizon and sample times must be nonnegative and finite")
    bound = max([horizon, *times])
    start = RoutineOrbit(N, beta, gamma, c0, q0, S0, I0)
    Sc = start.Sc
    triggered = strategy != "routine" and start.peak > eta
    t1 = t2 = cum_exit = None
    cum_at_tail = J_end = tail_origin = 0.0
    tail = start
    if triggered:
        x1 = brentq(lambda x: start.infected(x) - eta, 0, start.x_peak,
                    xtol=5e-16, rtol=1e-14)
        t1 = start.time_to(x1)
        Sstar, _, Cstar = start.state(x1)
        pstar = Sstar / Sc
        b = (1 - beta) * (1 - q0)

        def plateau_rates(z, _):
            p = max(1.0, pstar - z)
            y = _control_product(p, b, wq / wc, strategy)
            dt_dz = N / (c0 * eta * (y - b))
            cost = wc * (1 - y / p)**2 + wq * (1 - 1 / y)**2
            return [dt_dz, dt_dz * cost, beta * Sc * y / (y - b)]

        width = pstar - 1
        plat = solve_ivp(plateau_rates, [0, width], [0.0, 0.0, 0.0],
                         method="DOP853", dense_output=True, rtol=1e-10,
                         atol=5e-12, max_step=width/28)
        if not plat.success:
            raise RuntimeError(plat.message)
        dt, J_end, extra_cases = map(float, plat.y[:, -1])
        t2 = t1 + dt
        cum_exit = Cstar + extra_cases
        tail_origin, cum_at_tail = t2, cum_exit
        tail = RoutineOrbit(N, beta, gamma, c0, q0, Sc, eta)
        start_at = start.history(min(bound, t1))

    tail_at = tail.history(max(0, bound - tail_origin))

    def evaluate(t):
        J, c, q = 0.0, c0, q0
        if triggered and t < t1:
            S, I, C = start_at(t)
        elif triggered and t < t2:
            z = brentq(lambda z: plat.sol(z)[0] - (t - t1), 0, width,
                       xtol=5e-16, rtol=1e-14)
            p = pstar - z
            y = _control_product(p, b, wq / wc, strategy)
            c, q = c0 * y / p, 1 - (1 - q0) / y
            S, I = Sc * p, eta
            _, J, extra = plat.sol(z)
            C = Cstar + extra
        else:
            S, I, C = tail_at(t - tail_origin)
            C, J = C + cum_at_tail, J_end
        return {k: float(v) for k, v in zip(("t","S","I","cum","J","c","q"), (t,S,I,C,J,c,q))}

    final = evaluate(horizon)
    if triggered and horizon >= t1:
        peak_horizon = eta
    else:
        peak_horizon = start.peak if final["S"] <= Sc else final["I"]
    dt_end, extra_end = tail.descending_one()
    return dict(triggered=triggered, t1=t1, t2=t2, Sc=Sc, baseline_peak=start.peak,
                peak=eta if triggered else start.peak, peak_horizon=peak_horizon,
                J_horizon=final["J"], I_horizon=final["I"], S_horizon=final["S"],
                cum_horizon=final["cum"], J_end=J_end, cum_exit=cum_exit,
                t_end=None if dt_end is None else tail_origin + dt_end,
                cum_end=None if extra_end is None else cum_at_tail + extra_end,
                trajectory=[evaluate(t) for t in times])
