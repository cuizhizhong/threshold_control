"""NEW-4bl（N66）：图 4(c) 换成 I(t)，表 1、表 3 删 max(I+I_q)/eta 列，峰值移到补充 S1；数值不变。"""
import hashlib
import json

import params as PR
from conftest import SRC

ROOT = SRC.ROOT
RES = SRC.HERE / 'results'
BV = (RES / 'new4bv/xian_theta_delta1p8.json').exists()


def text(rel):
    return (ROOT / rel).read_text(encoding='utf-8')


def test_figure4_receipt():
    rec = json.loads((RES / 'new4bl_fig4.json').read_text(encoding='utf-8'))
    for rel, digest in rec['inputs_sha256'].items():
        assert hashlib.sha256((ROOT / rel).read_bytes()).hexdigest() == digest, rel
    for p, h in ((rec['output']['pdf'], rec['output']['sha256']), (rec['superseded']['path'], rec['superseded']['sha256'])):
        assert hashlib.sha256((ROOT / p).read_bytes()).hexdigest() == h
    assert min(float(s) for s in rec['output']['text_sizes_pt']) >= 8.5
    assert rec['scientific_activity'] == dict(ode_solves=0, optimization_solves=0, fits=0)


def test_panel_c_supports_text():
    """6.2 节末段：三种控制都把 I 维持在 eta，退出后 I 不再上升，差别在于维持多久。"""
    rec = json.loads((RES / 'new4bl_fig4.json').read_text(encoding='utf-8'))
    num = text('paper/sections/06_numerics.tex')
    for key, name in (('contact_only', '仅减少接触'), ('quarantine_only', '仅隔离控制'), ('minimum_cost', '成本最优控制')):
        v = rec['panel_c'][key]
        assert v['I_max'] <= rec['eta'] * (1 + 1e-9) and v['max_dev_on_threshold'] < 1e-6
        assert v['max_increase_after_exit'] <= 1e-9
        assert f"{name} & {v['duration']:.2f} &" in num
    assert '(c) 非隔离感染者人数 $I$' in num and '(I+I_q)/\\eta' not in num


def test_peaks_moved_to_s1():
    s1, num, xt = (text(f'paper/{p}') for p in ('supplement_sections/S1_medical.tex', 'sections/06_numerics.tex',
                                                'sections/07_xian.tex'))
    base = json.loads((RES / 'new4at_fig4.json').read_text(encoding='utf-8'))['checks']['laws']
    xian_path = RES / ('new4bv/xian_theta_delta1p8.json' if BV else 'new4w/xian_theta001.json')
    xian = json.loads(xian_path.read_text(encoding='utf-8'))['laws']
    for P, vals, kap in ((PR.BASE, [base[k]['peak_ratio_table'] for k in ('contact_only', 'quarantine_only', 'minimum_cost')], '4.42'),
                         (PR.XIAN, [xian[k]['peak_ratio'] for k in ('c_only', 'q_only', 'opt')], '5.63')):
        a, b, c = (f'{v:.2f}' for v in vals)
        assert f'${a}$、${b}$ 与 ${c}$（$\\kappa_I\\approx{kap}$' in s1
        kappa = 1 + (P.beta * P.c0 * P.S0 / P.N - P.gamma) / P.delta_q
        assert f'{kappa:.2f}' == kap and max(vals) < kappa
    t_peak = '8.77' if BV else '9.36'
    assert f'启动后约 ${t_peak}$ d）' in s1 and t_peak not in xt
    for t in (num, xt):
        assert 'max_t(I+I_q)' not in t and '峰值统计至' not in t
    assert '重症床位' not in num
