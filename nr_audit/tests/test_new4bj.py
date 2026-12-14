"""NEW-4bj（N64）：全套 13 幅图统一为 Times New Roman／STIX、纸面字号 9–10 pt，稿件按版心宽 1:1 引用。"""
import hashlib
import json
import re

import pytest

from conftest import SRC
import new4bj_supersede as NB

ROOT = SRC.ROOT
RES = SRC.HERE / 'results' / 'new4bj_figures.json'
USES = {
    'Fig1_combined': 'paper/sections/02_model.tex', 'Fig2': 'paper/sections/03_single_control.tex',
    'threshold_tradeoff': 'paper/sections/03_single_control.tex',
    'joint_compare_baseline': 'paper/sections/06_numerics.tex', 'Main6': 'paper/sections/06_numerics.tex',
    'xian_observed_fit': 'paper/supplement_sections/S6_xian.tex', 'Main8': 'paper/supplement_sections/S6_xian.tex',
    'xian_strategy_process': 'paper/sections/07_xian.tex',
    'S1': 'paper/supplement_sections/S2_single_control.tex', 'S2': 'paper/supplement_sections/S2_single_control.tex',
    'S3': 'paper/supplement_sections/S2_single_control.tex', 'S4': 'paper/supplement_sections/S2_single_control.tex',
    'S6': 'paper/supplement_sections/S5_weight_structure.tex',
}
TEXT_WIDTH_MM = 452.9679 / 72 * 25.4


@pytest.fixture(scope='module')
def rec():
    return json.loads(RES.read_text(encoding='utf-8'))


def test_all_thirteen_registered(rec):
    assert set(rec['figures']) == set(USES)
    assert rec['style']['tick'] == 9.0 and rec['style']['legend'] == 9.0 and rec['style']['label'] == 10.0
    assert rec['rc']['font.serif'] == ['Times New Roman'] and rec['rc']['mathtext.fontset'] == 'stix'


@pytest.mark.parametrize('name', sorted(USES))
def test_output_fonts_sizes_and_use(rec, name):
    out = rec['figures'][name]['output']
    pdf = ROOT / out['pdf']
    assert hashlib.sha256(pdf.read_bytes()).hexdigest() == out['sha256']
    if name == 'Fig1_combined':
        # (a) 为作者的仓室示意图，原样裁边引用；只检查 (b) 与 (a)(b) 标签
        assert any('TimesNewRoman' in f for f in out['fonts'])
        sizes = out['panel_b_text_sizes_pt']
    else:
        assert out['fonts'] and all(re.search(r'TimesNewRoman|STIXGeneral', f) for f in out['fonts'])
        assert abs(out['size_mm'][0] - TEXT_WIDTH_MM) < .05
        sizes = out['text_sizes_pt']
    assert min(float(s) for s in sizes) >= 8.5, sizes
    text = (ROOT / USES[name]).read_text(encoding='utf-8')
    if name in NB.RETIRED_SINGLE_CONTROL_FIGURES:
        NB.assert_single_control_figure_retired(name, text)
        return
    if name == 'Fig2' and NB.fig2_superseded_by_new4bw(text):                       # NEW-4bw
        return
    if name == 'joint_compare_baseline' and NB.fig4_superseded_by_new4bl(text):     # NEW-4bl（N66）
        return
    if name == 'Main6' and NB.fig5_superseded_by_new4bn(text):                      # NEW-4bn
        return
    if name == 'Main8' and NB.fig7_superseded_by_new4bn(text):                      # NEW-4bn
        return
    if name == 'xian_observed_fit' and NB.NEW4BO6.exists():
        assert NB.fig6_superseded_by_new4bo(text)
        assert f'{{figures/new4bj/{name}.pdf}}' not in text
        return
    if NB.fig_superseded_by_new4bp(name, text):                                     # NEW-4bp
        return
    if NB.fig_superseded_by_new4bq(name, text):                                     # NEW-4bq
        return
    if NB.fig_superseded_by_new4bs(name, text):                                     # NEW-4bs
        return
    if name == 'S6' and NB.s6_removed_by_new4bs(text):                              # NEW-4bs 退出单独旧图 S5
        return
    assert f'\\includegraphics[width=\\textwidth]{{figures/new4bj/{name}.pdf}}' in text


def test_fig2_port_matches_text(rec):
    c = rec['figures']['Fig2']['checks']
    assert abs(c['t1'] - 3.175) < 5e-4 and abs(c['q1'] - .7565) < 5e-5
    assert abs(c['dt'] - 5.903) < 5e-4 and abs(c['I_peak_base'] - 300.4) < .05
    assert c['I_dev_on_arc'] < 1e-6


def test_legacy_figures_kept_and_superseded():
    for old in NB.OLD_TO_NEW:
        assert (ROOT / 'paper' / old).exists(), old
    xt = (ROOT / 'paper/sections/07_xian.tex').read_text(encoding='utf-8')
    assert 'Routine control' not in json.dumps(json.loads(RES.read_text(encoding='utf-8')))
    assert NB.superseded('figures/new4w/xian_strategy_process.pdf', xt)
    if NB.NEW4BV.exists():
        fit = (ROOT / USES['xian_observed_fit']).read_text(encoding='utf-8')
        for batch in ('new4p', 'new4bj', 'new4bo'):
            old = f'paper/figures/{batch}/xian_observed_fit.pdf'
            assert NB.superseded(old, fit)
            assert not NB.superseded(old, xt)
