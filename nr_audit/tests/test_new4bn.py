"""NEW-4bn：图 5、图 7 的 (a) 改刻度、去水平权重线，(b)(c) 纵轴补 (S)；数据同 NEW-4bj。"""
import hashlib
import json

import pytest

from conftest import SRC
import new4bj_supersede as NB

ROOT = SRC.ROOT


@pytest.mark.parametrize('name', ['new4bn_fig5', 'new4bn_fig7'])
def test_receipt(name):
    rec = json.loads((SRC.HERE / f'results/{name}.json').read_text(encoding='utf-8'))
    for p, h in [*rec['inputs_sha256'].items(), (rec['output']['pdf'], rec['output']['sha256']),
                 (rec['superseded']['path'], rec['superseded']['sha256'])]:
        assert hashlib.sha256((ROOT / p).read_bytes()).hexdigest() == h, p
    assert rec['checks_equal_new4bj'] and min(float(s) for s in rec['output']['text_sizes_pt']) >= 8.5
    assert rec['scientific_activity']['ode_solves'] == rec['scientific_activity']['fits'] == 0


def test_caption_matches_figure():
    num = (ROOT / 'paper/sections/06_numerics.tex').read_text(encoding='utf-8')
    assert ('{figures/new4bn/Main6.pdf}' in num or NB.fig_superseded_by_new4bq('Main6', num)
            or NB.fig_superseded_by_new4bs('Main6', num)) and '彩色虚线' not in num
    bw = (SRC.HERE / 'results/new4bw_fig2.json').exists()
    cap_pat = ('(b) 接触率 $c_c^*(S)$ 与 (c) 隔离比例 $q_c^*(S)$，取 $r=1,2,3.17,5,15$' if bw
               else '(b) 接触率 $c_c^*(S)$；(c) 隔离比例 $q_c^*(S)$，均取 $r=1,2,3.17,5,15$。')
    assert cap_pat in num and '纵轴 $r$ 为对数刻度' in num
    s6 = (ROOT / 'paper/supplement_sections/S6_xian.tex').read_text(encoding='utf-8')
    assert ('{figures/new4bn/Main8.pdf}' in s6 or NB.fig_superseded_by_new4bq('Main8', s6)
            or NB.fig_superseded_by_new4bs('Main8', s6)) and '彩色虚线' not in s6
    rec = json.loads((SRC.HERE / 'results/new4bn_fig7.json').read_text(encoding='utf-8'))
    assert '均取 $r=' + ','.join(f'{r:g}' for r in rec['representative_r']) + '$' in s6
