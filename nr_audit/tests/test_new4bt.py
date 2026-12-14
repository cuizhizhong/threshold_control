"""NEW-4bt（2026-12-11 作者确认写入）：补充 S5 完整打磨版及 2x2 控制轨迹对比图核验。"""
import hashlib
import json
import re

import pytest

from conftest import SRC
import new4bj_supersede as NB

ROOT = SRC.ROOT
RECEIPT = SRC.HERE / 'results/new4bt_s5_return.json'


def sha(rel):
    return hashlib.sha256((ROOT / rel).read_bytes()).hexdigest()


def text(rel):
    return (ROOT / rel).read_text(encoding='utf-8')


def test_receipt_and_figure_identity():
    rec = json.loads(RECEIPT.read_text(encoding='utf-8'))
    assert rec['scientific_activity'] == {'ode_solves': 0, 'optimization_solves': 0}
    out = rec['output']
    assert out['pdf'] == 'paper/figures/new4bt/S5_return_controls.pdf'
    assert sha(out['pdf']) == out['sha256']
    assert out['size_mm'][0] == pytest.approx(159.8, abs=0.1)
    assert out['size_mm'][1] == pytest.approx(110.0, abs=0.1)
    fonts = out['fonts']
    assert fonts and all(re.search(r'TimesNewRoman|STIXGeneral', f) for f in fonts), fonts
    for rel, expected in rec['inputs_sha256'].items():
        assert sha(rel) == expected, rel


def test_trajectories_match_return14_summary():
    rec = json.loads(RECEIPT.read_text(encoding='utf-8'))
    summary = json.loads((SRC.HERE / 'results/new4w/return14_summary.json').read_text(encoding='utf-8'))
    for case in ('base', 'xian'):
        c_sum = summary['cases'][case]
        for kind in ('q_only', 'c_only', 'opt_noreturn', 'cost'):
            row = rec['trajectories'][case][kind]
            ref = c_sum['optimization']['cost']['final_replay'] if kind == 'cost' else c_sum['references'][kind]
            assert row['duration'] == pytest.approx(ref['duration'], rel=0, abs=1e-12)
            assert row['J'] == pytest.approx(ref['J'], rel=0, abs=1e-12)
            assert row['C_Tcut'] == pytest.approx(ref['C_Tcut'], rel=0, abs=1e-9)
    # 基准下重新优化接触率降幅小于无回流律，西安下更深
    assert rec['trajectories']['base']['cost']['c_min'] > rec['trajectories']['base']['opt_noreturn']['c_min']
    assert rec['trajectories']['xian']['cost']['c_min'] < rec['trajectories']['xian']['opt_noreturn']['c_min']


def test_s5_text_and_figure_references():
    s5 = text('paper/supplement_sections/S7_return.tex')
    assert '{figures/new4bt/S5_return_controls.pdf}' in s5 or NB.fig_superseded_by_new4bv('S5_return_controls', s5)
    for snippet in (
        r'\label{fig:sup:return-controls}',
        r'图~\ref{fig:sup:return-controls}',
        r'由于 $\omega S_q$ 仍向 $S$ 补充易感者',
        r'当 $\omega>0$ 时，$\dot S$ 依赖 $S_q$',
        r'正文表~\ref*{tab:joint:compare}与表~\ref{tab:xian:joint-compare}',
        r'\nrRwBaseQDtNoret',
        r'\nrRwXianQDtNoret',
        r'\nrRwBaseDiffPctNoret',
        r'\nrRwBaseDiffPct',
        r'\nrRwXianDiffPctNoret',
        r'\nrRwXianDiffPct',
    ):
        assert snippet in s5, snippet
    for gone in (
        '区间数由 $20$ 逐级加密到 $160$',
        '从十组初始猜测出发求解',
        '按接触率降幅首次超过仅减少接触时降幅的 $1\\%$ 定位',
    ):
        assert gone not in s5, gone
