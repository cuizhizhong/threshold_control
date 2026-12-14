"""西安全过程图的观测日、窗口结束线及四种控制轨迹。"""
import json

import matplotlib.pyplot as plt
from matplotlib.colors import same_color
import numpy as np
import pandas as pd

import plot_new4bu_fig8 as BU
import new4bj_supersede as NB
from audit_common import RESULTS, ROOT


def test_day_ends_and_model_trajectories():
    previous = json.loads(BU.PREVIOUS_RECEIPT.read_text(encoding='utf-8'))['figures'][BU.NAME]
    fig, checks = BU.build_figure(previous)
    try:
        obs = pd.read_csv(BU.W.XI / 'observed.csv', parse_dates=['date'])
        days = (obs.date - obs.date.iloc[0]).dt.days + 1
        expected = np.column_stack((days, obs.total_cum))
        np.testing.assert_array_equal(fig.axes[3].collections[0].get_offsets(), expected)
        assert len(days) == 40 and checks['t_obs_end'] == days.iloc[-1] == 40
        for ax in fig.axes:
            end_line, = [line for line in ax.lines if same_color(line.get_color(), BU.W.P.GRAY)]
            np.testing.assert_array_equal(end_line.get_xdata(), [40, 40])

        controls = pd.read_csv(BU.W.XI / 'timeseries.csv').groupby('strategy')
        threshold = pd.read_csv(BU.W.W3 / 'xian_trajectories.csv').sort_values('t', kind='stable').groupby('strategy')
        trajectories = (threshold.get_group('quarantine_only'), controls.get_group('常规控制'),
                        controls.get_group('TDINN控制'), threshold.get_group('minimum_cost'))
        for index, trajectory in enumerate(trajectories):
            total = trajectory.Ctotal if 'Ctotal' in trajectory else trajectory.Cc + trajectory.Cq
            values = (trajectory.I, trajectory.c, trajectory.q, total, trajectory.Rt)
            for ax, y in zip(fig.axes, values, strict=True):
                curve = ax.lines[index]
                np.testing.assert_array_equal(curve.get_xdata(), trajectory.t)
                np.testing.assert_array_equal(curve.get_ydata(), y)
        assert all(ax.lines[3].get_linestyle() == '--' for ax in fig.axes)
    finally:
        plt.close(fig)


def test_published_figure_and_caption():
    rec = json.loads((RESULTS / 'new4bu_fig8.json').read_text(encoding='utf-8'))
    old = json.loads(BU.PREVIOUS_RECEIPT.read_text(encoding='utf-8'))['figures'][BU.NAME]['output']
    assert rec['superseded'] == dict(path=old['pdf'], sha256=old['sha256'])
    assert BU.B.sha(ROOT / old['pdf']) == old['sha256']
    output = rec['output']
    assert output['pdf'] == 'paper/figures/new4bu/xian_strategy_process.pdf'
    assert BU.B.sha(ROOT / output['pdf']) == output['sha256']
    for key in ('size_mm', 'fonts', 'text_sizes_pt'):
        assert output[key] == old[key]
    assert rec['scientific_activity'] == dict(ode_solves=0, optimization_solves=0, fits=0)
    assert rec['checks']['observations'] == dict(count=40, first=[1, 1], last=[40, 2050])
    assert rec['checks']['t_obs_end'] == 40
    for path in BU.CSV_INPUTS:
        assert BU.B.text_sha(path) == rec['inputs'][path.relative_to(ROOT).as_posix()]['content_sha256']
    chapter = (ROOT / 'paper/sections/07_xian.tex').read_text(encoding='utf-8')
    if NB.fig_superseded_by_new4bv('xian_strategy_process', chapter):
        assert r'西安（Delta，$\eta\approx\num{16558}$）与海南（Omicron，$\eta\approx\num{102768}$）情景下三种策略的全过程比较' in chapter
    else:
        assert r'\includegraphics[width=\textwidth]{figures/new4bu/xian_strategy_process.pdf}' in chapter
        assert r'维持在 $1$（图~\ref{fig:xian:strategy-process}(e)）' in chapter
        assert r'四种策略的全过程比较（成本最优控制取 $w_c=1,w_q=2$）' in chapter
