"""NEW-4bp：总累计感染改记 I_cum、全文统一称“累计感染 / 总累计感染”并重绘 5 幅受影响图件。"""
import hashlib
import json
import pathlib
import re

import pytest

from conftest import SRC
import new4bj_supersede as NB

ROOT = SRC.ROOT
RES = SRC.HERE / 'results' / 'new4bp_icum.json'
TEXT_WIDTH_MM = 452.9679 / 72 * 25.4
USES = {
    'threshold_tradeoff': 'paper/sections/03_single_control.tex',
    'xian_strategy_process': 'paper/sections/07_xian.tex',
    'S1': 'paper/supplement_sections/S2_single_control.tex',
    'S2': 'paper/supplement_sections/S2_single_control.tex',
    'S4': 'paper/supplement_sections/S2_single_control.tex',
}


@pytest.fixture(scope='module')
def rec():
    return json.loads(RES.read_text(encoding='utf-8'))


@pytest.mark.parametrize('name', sorted(USES))
def test_new4bp_receipt_and_figures(rec, name):
    assert set(rec['figures']) == set(USES)
    assert rec['scientific_activity'] == dict(ode_solves=0, optimization_solves=0, fits=0)
    item = rec['figures'][name]
    out = item['output']
    sup = item['superseded']
    assert hashlib.sha256((ROOT / out['pdf']).read_bytes()).hexdigest() == out['sha256']
    assert hashlib.sha256((ROOT / sup['path']).read_bytes()).hexdigest() == sup['sha256']
    assert out['fonts'] and all(re.search(r'TimesNewRoman|STIXGeneral', f) for f in out['fonts'])
    assert abs(out['size_mm'][0] - TEXT_WIDTH_MM) < 0.05
    assert min(float(s) for s in out['text_sizes_pt']) >= 8.5
    tex = (ROOT / USES[name]).read_text(encoding='utf-8')
    if name in NB.RETIRED_SINGLE_CONTROL_FIGURES:
        NB.assert_single_control_figure_retired(name, tex)
    else:
        assert NB.fig_superseded_by_new4bp(name, tex) or NB.fig_superseded_by_new4bq(name, tex)


def test_unified_wording_and_icum_notation():
    active = [
        ROOT / 'paper/flatten_curve_analysis_cn.tex',
        ROOT / 'paper/flatten_curve_supplement_cn.tex',
        *sorted((ROOT / 'paper/sections').glob('*.tex')),
        *sorted((ROOT / 'paper/appendices').glob('*.tex')),
        *[p for p in sorted((ROOT / 'paper/supplement_sections').glob('*.tex'))
          if p.name not in ('S3_inflection.tex', 'S4_explicit_control.tex')],
    ]
    for p in active:
        t = p.read_text(encoding='utf-8')
        for forbidden in ('累计新增感染', '\\Itcum', 'I_{t_{\\rm cum}}', 'I_{t_{\\mathrm{cum}}}', 'I_{q_{\\rm cum}}'):
            assert forbidden not in t, f'{p.name}: found {forbidden}'
    m = (ROOT / 'paper/sections/02_model.tex').read_text(encoding='utf-8')
    assert 'I_{\\rm cum}(T)=\\int_0^T\\frac{\\beta c}{N}SI\\,dt' in m
    assert '不含初始感染者' in m
