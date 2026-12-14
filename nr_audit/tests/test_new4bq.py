"""NEW-4bq（2026-12-07 作者拍板选 A）：图 5、图 7、补充放大图改画 u_c^*(S)，并删除原命题 5.4 及其证明。"""
import hashlib
import json
import re

import numpy as np
import pytest

import allocation
from conftest import SRC
import new4bj_supersede as NB

ROOT = SRC.ROOT
RECEIPT = SRC.HERE / 'results/new4bq_phase_uc.json'


def sha(rel):
    return hashlib.sha256((ROOT / rel).read_bytes()).hexdigest()


def text(rel):
    return (ROOT / rel).read_text(encoding='utf-8')


@pytest.mark.parametrize('name', ['Main6', 'Main8', 'S6', 'S4'])
def test_receipt_and_outputs(name):
    rec = json.loads(RECEIPT.read_text(encoding='utf-8'))
    item = rec['figures'][name]
    for p, h in [*item['inputs_sha256'].items(), (item['output']['pdf'], item['output']['sha256']),
                 (item['superseded']['path'], item['superseded']['sha256'])]:
        assert sha(p) == h, p
    if 'superseded_new4bj' in item:
        assert sha(item['superseded_new4bj']['path']) == item['superseded_new4bj']['sha256']
    fonts = item['output']['fonts']
    assert fonts and all(re.search(r'TimesNewRoman|STIXGeneral', f) for f in fonts), fonts
    assert min(float(s) for s in item['output']['text_sizes_pt']) >= 8.5
    act = rec['scientific_activity']
    assert act['ode_solves'] == act['phase_background_solves'] == act['new_classifications'] == act['fits'] == 0


def test_manuscript_uses_new4bq_and_uc():
    num = text('paper/sections/06_numerics.tex')
    assert ('{figures/new4bq/Main6.pdf}' in num or NB.fig_superseded_by_new4bs('Main6', num)) and '{figures/new4bn/Main6.pdf}' not in num
    bw = (SRC.HERE / 'results/new4bw_fig2.json').exists()
    assert ('接触率相对降幅 $u_c^*(S)=1-c_c^*(S)/c_0$' if bw else '减少接触的归一化强度 $u_c^*(S)=1-c_c^*(S)/c_0$') in num
    assert 'y=\\frac{1-c_c^*(S)/c_0}{1-S_c/S}' not in num
    s6 = text('paper/supplement_sections/S6_xian.tex')
    assert ('{figures/new4bq/Main8.pdf}' in s6 or NB.fig_superseded_by_new4bs('Main8', s6)) and '{figures/new4bn/Main8.pdf}' not in s6
    assert '黑色数字标注等高线的 $u_c^*(S)$ 值' in s6
    s5 = text('paper/supplement_sections/S5_weight_structure.tex')
    if NB.s6_removed_by_new4bs(s5):
        assert '{figures/new4bj/S6.pdf}' not in s5 and '{figures/new4bq/S6.pdf}' not in s5
    else:
        assert '{figures/new4bq/S6.pdf}' in s5 and '{figures/new4bj/S6.pdf}' not in s5
        assert '背景颜色表示减少接触的归一化强度 $u_c^*(S)=1-c_c^*(S)/c_0$' in s5
    s2 = text('paper/supplement_sections/S2_single_control.tex')
    NB.assert_single_control_figure_retired('S4', s2)


def test_terminal_allocation_removed_cleanly():
    active = (
        list((ROOT / 'paper/sections').glob('*.tex'))
        + list((ROOT / 'paper/appendices').glob('*.tex'))
        + [p for p in (ROOT / 'paper/supplement_sections').glob('*.tex')
           if not p.name.startswith(('S3_', 'S4_'))]
        + [ROOT / 'paper/flatten_curve_analysis_cn.tex', ROOT / 'paper/flatten_curve_supplement_cn.tex']
    )
    for p in active:
        t = p.read_text(encoding='utf-8')
        for gone in ('prop:joint:terminal-allocation', 'eq:joint:terminal-ratio', 'sec:proof:terminal-allocation'):
            assert gone not in t, (p.name, gone)


@pytest.mark.parametrize(('case_name', 'kind', 'level'), [
    ('base', 'internal', 0.2),
    ('base', 'endpoint', 0.5),
    ('xian', 'internal', 0.3),
    ('xian', 'endpoint', 0.5),
])
def test_contour_reaches_jump_on_global_branch(case_name, kind, level):
    """检验真正绘出的等值线到达跳变处，终点两种可行组合成本相同。"""
    from plot_new4bq_phase_uc import contour_segments

    if case_name == 'base':
        case = json.loads(text('nr_audit/results/new4d_figure7.json'))['cases']['base']
    else:
        case = json.loads(text('nr_audit/results/new4w/xian_theta001.json'))['phase']['case']
    b = case['b']
    x = 1 - level
    segments = contour_segments(b, case['z_star'], level, (0.92, 20.0))
    assert len(segments) > 0
    for segment in segments:
        # 全局代价比较允许跳变处有两个最小点，也能识别仅满足驻点条件的曲线。
        indices = np.linspace(0, len(segment) - 1, min(len(segment), 13), dtype=int)
        for z, r in segment[indices]:
            assert 1 / z <= x <= 1
            _, minimum, _ = allocation.argmin_state(z, b, 1.0, r)
            assert allocation.objective_x(x, z, b, 1.0, r) == pytest.approx(minimum, rel=1e-8)

    # 冻结缓存给出等值线与跳变曲线交点的独立包围区间。
    jumps = [p for p in case['gamma'] if p['kind'] == kind]
    before, after = next((a, c) for a, c in zip(jumps, jumps[1:]) if a['x_left'] >= x >= c['x_left'])
    hits = [(z, r) for seg in segments for z, r in [seg[0], seg[-1]]
            if before['z'] <= z <= after['z'] and before['r'] <= r <= after['r']]
    assert len(hits) == 1, (case_name, kind, level, hits)
    z, r = hits[0]
    # 另一最小点在较高接触率分支。检查成本相等，防止曲线在邻近跳变时过早终止。
    cutoff = (x + min(before['x_right'], after['x_right'])) / 2
    roots = np.roots(allocation.stationary_poly_x(z, b, 1.0, r))
    other = [1.0] + [v.real for v in roots if abs(v.imag) < 1e-9 and cutoff < v.real < 1]
    other_cost = min(allocation.objective_x(v, z, b, 1.0, r) for v in other)
    assert allocation.objective_x(x, z, b, 1.0, r) == pytest.approx(other_cost, rel=1e-8)
