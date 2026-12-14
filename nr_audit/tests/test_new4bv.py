"""NEW-4bv（2026-12-14）：西安阈值同步至分省 ICU + Delta 1.8% 上界，正文第 7 章与补充 S4 扩展至五地区实际疫情情景。"""
import hashlib
import json
import math
import re
import subprocess

import pytest

import params as PR
from conftest import SRC

ROOT = SRC.ROOT
RES = SRC.HERE / 'results' / 'new4bv'

FIG_USES = {
    'joint_compare_baseline': 'paper/sections/06_numerics.tex',
    'Main8': 'paper/supplement_sections/S6_xian.tex',
    'Main8_delta_3cities': 'paper/sections/07_xian.tex',
    'Main9_omicron_2provinces': 'paper/sections/07_xian.tex',
    'xian_strategy_process': 'paper/sections/07_xian.tex',
    'S4_five_regions_fit': 'paper/supplement_sections/S6_xian.tex',
    'S5_return_controls': 'paper/supplement_sections/S7_return.tex',
}

NEW_BIB_KEYS = (
    'Zhang2022YangzhouDelta',
    'Chen2022ShanghaiOmicron',
    'GuangzhouStat2021',
    'YangzhouStat2021',
    'HainanStat2022',
    'XinjiangStat2022',
)


def sha(rel):
    return hashlib.sha256((ROOT / rel).read_bytes()).hexdigest()


def text(rel):
    return (ROOT / rel).read_text(encoding='utf-8')


@pytest.fixture(scope='module')
def figs():
    return json.loads((RES / 'new4bv_figures.json').read_text(encoding='utf-8'))


@pytest.fixture(scope='module')
def xian():
    return json.loads((RES / 'xian_theta_delta1p8.json').read_text(encoding='utf-8'))


@pytest.fixture(scope='module')
def five():
    return json.loads((RES / 'five_regions_summary.json').read_text(encoding='utf-8'))


@pytest.fixture(scope='module')
def ret14():
    return json.loads((RES / 'return14_summary.json').read_text(encoding='utf-8'))


@pytest.mark.parametrize('name', sorted(FIG_USES))
def test_new4bv_figures_hashes_fonts_and_use(figs, name):
    item = figs['figures'][name]
    out = item['output']
    assert out['pdf'] == f'paper/figures/new4bv/{name}.pdf'
    assert sha(out['pdf']) == out['sha256']
    if 'superseded' in item:
        sup = item['superseded']
        assert sha(sup['path']) == sup['sha256']
    # 检查嵌入字体全部为 Times New Roman / STIX
    out_fonts = subprocess.check_output(['pdffonts', str(ROOT / out['pdf'])], text=True)
    font_names = [line.split()[0] for line in out_fonts.splitlines()[2:] if line.strip()]
    assert font_names and all(re.search(r'TimesNewRoman|STIXGeneral', f) for f in font_names), font_names
    tex = text(FIG_USES[name])
    assert f'{{figures/new4bv/{name}.pdf}}' in tex


def test_five_regions_fit_replaces_both_figures(figs):
    assert set(figs['figures']) == set(FIG_USES)
    item = figs['figures']['S4_five_regions_fit']
    assert item['superseded']['path'] == 'paper/figures/new4bo/xian_observed_fit.pdf'
    source = 'nr_audit/multi_region_experiment/step1_package/figures/figS_five_regions_fit.pdf'
    assert sha(source) == item['output']['sha256']
    main = text('paper/sections/07_xian.tex')
    supp = text(FIG_USES['S4_five_regions_fit'])
    assert main.count(r'补充图~\ref*{fig:sup:five-regions-fit}、\ref*{fig:xian:joint}') == 1
    assert supp.count(r'图~\ref{fig:sup:five-regions-fit}') == 1
    assert supp.count(r'\includegraphics[width=\textwidth]{figures/new4bv/S4_five_regions_fit.pdf}') == 1
    for old in ('fig:xian:observed-fit', 'fig:sup:four-regions-fit',
                'xian_observed_fit.pdf', 'S4_four_regions_fit.pdf'):
        assert old not in main and old not in supp, old


def test_xian_threshold_ode_and_tables(xian, figs):
    X = PR.XIAN
    # 历史 params.XIAN.eta 仍保持 0.002N
    assert X.eta == 0.002 * X.N == 26326.0
    kappa = 1 + (X.beta * X.c0 * X.S0 / X.N - X.gamma) / X.delta_q
    theta_max = 3.57e-5 / (0.018 * 0.28 * kappa)
    assert abs(xian['kappa_I'] - kappa) < 1e-12
    assert abs(xian['theta'] - theta_max) < 1e-15
    assert abs(xian['eta'] - theta_max * X.N) < 1e-9
    assert figs['theta_xian'] == xian['theta'] and figs['eta_xian'] == xian['eta']
    assert xian['start']['lambertw_vs_brentq_rel'] < 1e-12
    assert abs(xian['start']['residual_I']) < 1e-8
    for law in ('c_only', 'alpha', 'q_only', 'opt'):
        ode = xian['laws'][law]['ode']
        assert ode['plateau_abs_dev'] < 1e-9
        assert ode['post_upcross_eta'] == []

    # 西安三种控制的补充表、医疗需求及第 8 章的时长与结果一致
    d8 = text('paper/sections/08_discussion.tex')
    s1 = text('paper/supplement_sections/S1_medical.tex')
    s6 = text('paper/supplement_sections/S6_xian.tex')
    for law, label in (('c_only', '仅减少接触'), ('q_only', '仅隔离控制'), ('opt', '成本最优控制')):
        r = xian['laws'][law]
        row = (f"{label} & {r['dt']:.2f} & {r['t_end']:.2f} & "
               f"{r['total_to_clearance'] / 1e6:.3f} & {r['dSq'] / 1e6:.3f} & {r['J']:.2f}\\\\")
        assert row in s6, row
    assert round(xian['laws']['q_only']['t_end'] - xian['laws']['q_only']['t1']) == 321
    assert '西安情景则约 $321$ d' in d8
    assert f"启动后约 ${xian['extra']['t_peak_after_t1_q']:.2f}$ d）" in s1
    assert '85\\%--$88\\%$' not in s1 and '$85\\%$--$88\\%$' in s1 and '$53\\%$--$63\\%$' in s1
    # 保留原始扫描的核验，设计阈值行应与入稿的仅隔离控制结果一致。
    assert len(xian['eta_scan']) == 8
    design, = (row for row in xian['eta_scan'] if row['is_design'])
    assert design['theta'] == xian['theta']
    assert design['q1'] == xian['start']['q_max']
    for key in ('dt', 't_end', 'J', 'total_to_clearance'):
        assert design[key] == xian['laws']['q_only'][key]


def test_five_regions_formulas_and_summary_table(five):
    by_key = {r['key']: r for r in five['regions']}
    assert set(by_key) == {'xian', 'yangzhou', 'guangzhou', 'hainan', 'xinjiang'}
    order = ['xian', 'yangzhou', 'guangzhou', 'hainan', 'xinjiang']
    s6 = text('paper/supplement_sections/S6_xian.tex')
    # 确认多地区汇总已去掉候选 q_0 敏感性与累计 R^2，改报相对误差
    assert '候选' not in s6 and 'R^2' not in s6
    rel_errs = [by_key[k]['fit']['rel_cum_err'] * 100 for k in order]
    assert f'${min(rel_errs):.1f}\\%$--${max(rel_errs):.1f}\\%$' in s6

    # 校验五地区核心解析公式与紧度比例
    delta_tights, omicron_tights = [], []
    for k in order:
        r = by_key[k]
        p = r['params']
        S0 = r['N'] - p['I0']
        kappa = 1 + (p['beta'] * p['c0'] * S0 / r['N'] - p['gamma']) / p['delta_q']
        p_icu = r['medical']['severe_rate'] * 0.28
        theta = (r['medical']['icu_per_100k'] * 1e-5) / (p_icu * kappa)
        assert abs(r['medical']['kappa_I'] - kappa) < 1e-10
        assert abs(r['medical']['theta'] - theta) < 1e-13
        assert abs(r['medical']['eta'] - theta * r['N']) < 1e-6
        Rc = p['beta'] * p['c0'] * (1 - p['q0']) / p['gamma']
        b = (1 - p['beta']) * (1 - p['q0'])
        z_sw = (3 + math.sqrt(9 - 8 * b)) / 2
        r_star = 16 / (b + math.sqrt(b * b - 8 * b + 8)) ** 2
        r_hat = (z_sw / (z_sw - 1)) ** 2
        st = r['structure']
        assert abs(st['Rc'] - Rc) < 1e-12
        assert abs(st['b'] - b) < 1e-12
        assert abs(st['two_b'] - 2 * b) < 1e-12
        assert abs(st['r_star'] - r_star) < 1e-10
        assert abs(st['r_hat'] - r_hat) < 1e-10
        assert st['has_inflection'] == (2 * b > 1)
        if r['variant'].startswith('Delta'):
            delta_tights.append(r['medical']['q_only_tightness_ratio'] * 100)
        else:
            omicron_tights.append(r['medical']['q_only_tightness_ratio'] * 100)
    assert round(min(delta_tights)) == 85 and round(max(delta_tights)) == 88
    assert round(min(omicron_tights)) == 53 and round(max(omicron_tights)) == 63

    # 校验五地区汇总表每一数值行与 five_regions_summary.json 一致
    def row_line(prefix, fmt_fn):
        return prefix + ' & ' + ' & '.join(fmt_fn(by_key[k]) for k in order) + r'\\'

    expected_rows = [
        row_line('常住人口 $N$（万）', lambda r: f"{r['N'] / 1e4:.2f}"),
        row_line('分省 ICU（张/10 万人）', lambda r: f"{r['medical']['icu_per_100k']:.2f}"),
        row_line(r'$\beta$ / $q_0$',
                 lambda r: f"{r['params']['beta']:.4f} / {r['params']['q0']:.4f}"),
        row_line(r'$\gamma$ / $\delta_q$（$\mathrm d^{-1}$）',
                 lambda r: f"{r['params']['gamma']:.4f} / {r['params']['delta_q']:.4f}"),
        row_line('总病例相对误差', lambda r: f"${r['fit']['rel_cum_err'] * 100:.1f}\\%$"),
        row_line('$R_c$ / $2b$', lambda r: f"{r['structure']['Rc']:.2f} / {r['structure']['two_b']:.3f}"),
        row_line(r'$\kappa_I$ / $\theta_{\max}$',
                 lambda r: f"{r['medical']['kappa_I']:.2f} / ${r['medical']['theta'] * 100:.3f}\\%$"),
        row_line(r'$\eta$ / $t_1$（d）',
                 lambda r: f"\\num{{{round(r['medical']['eta'])}}} / {r['structure']['t1']:.2f}"),
        row_line(r'$(r_*,\hat r,r_{\rm dis})$',
                 lambda r: f"$({r['structure']['r_star']:.2f},{r['structure']['r_hat']:.2f},{r['structure']['r_dis']:.2f})$"),
        row_line(r'仅隔离：$\Delta t$ / $J$',
                 lambda r: f"{r['r2_compare']['q_only']['dt']:.2f} / {r['r2_compare']['q_only']['J']:.2f}"),
        row_line(r'成本最优：$\Delta t$ / $J$',
                 lambda r: f"{r['r2_compare']['opt']['dt']:.2f} / {r['r2_compare']['opt']['J']:.2f}"),
        row_line(r'仅减接触：$\Delta t$ / $J$',
                 lambda r: f"{r['r2_compare']['c_only']['dt']:.2f} / {r['r2_compare']['c_only']['J']:.2f}"),
    ]
    for line in expected_rows:
        assert line in s6, line


def test_return14_new4bv_claims_and_macros(ret14):
    for case in ('base', 'xian'):
        c = ret14['cases'][case]
        a = c['answers']
        assert a['Q1_time_optimal_vs_q_only']['rel_diff'] < 1e-8
        assert a['Q1_time_optimal_vs_q_only']['c_only_slowest']
        q_dt = c['references']['q_only']['duration']
        c_dt = c['references']['c_only']['duration']
        assert 0.45 < q_dt / c_dt < 0.55
        prof = a['Q3_cost']['profile']
        assert prof['head'][0] > 0.999 and 0 < prof['first_tau_below_0p99'] < 0.5 and prof['min'] < 0.5
        assert 0 < a['Q3_cost']['gap_noreturn_law_percent'] < 5
        assert all(v in ('satisfied', 'boundary_roundoff') for v in a['Q4_threshold'].values())
        assert all(v < 1.0 for v in a['Q5_U_Tcut_over_Sc'].values())

    by = {m['macro']: m for m in json.loads((SRC.HERE / 'results/nr_numbers_map.json').read_text(encoding='utf-8'))['macros']}
    for case, tag, scale in (('base', 'Base', 1.0), ('xian', 'Xian', 1e6)):
        c = ret14['cases'][case]
        expected_src = ('nr_audit/results/new4bv/return14_summary.json'
                        if case == 'xian' else 'nr_audit/results/new4w/return14_summary.json')
        for ct, r in (('Q', c['references']['q_only']), ('C', c['references']['c_only']),
                      ('M', c['references']['opt_noreturn']), ('O', c['optimization']['cost']['final_replay'])):
            assert by[f'\\nrRw{tag}{ct}Dt']['value'] == r['duration']
            assert by[f'\\nrRw{tag}{ct}J']['value'] == r['J']
            assert by[f'\\nrRw{tag}{ct}Inf']['value'] == r['C_Tcut'] / scale
            assert by[f'\\nrRw{tag}{ct}Dt']['source'] == expected_src


def test_cross_doc_ref_star_and_new_bib_keys():
    # 主稿引用补充材料标签须带星号 \ref*，避免 xr-hyper 死链
    for rel in ('paper/sections/07_xian.tex', 'paper/sections/08_discussion.tex'):
        t = text(rel)
        assert not re.search(r'\\ref\{(?:sec:sup|tab:sup|fig:sup|lem:sup|prop:sup):', t), rel
    # 补充 S4 引用主稿标签须带星号 \ref*，五地区拟合图属同文档引用。
    s6 = text('paper/supplement_sections/S6_xian.tex')
    assert not re.search(r'\\ref\{(?:sec:xian|thm:s1:inflection|fig:joint:phase)\}', s6)
    # 6 条新增文献键均存在于 references.bib 且被正文或补充引用
    bib = text('paper/references.bib')
    active = text('paper/sections/07_xian.tex') + text('paper/supplement_sections/S6_xian.tex')
    for key in NEW_BIB_KEYS:
        assert f'{{{key},' in bib, key
        assert key in active, key


def test_delta_omicron_strategy_compare_table4_and_tracing_limit():
    cmp = json.loads((RES / 'strategy_compare_delta_omicron.json').read_text(encoding='utf-8'))
    xt = text('paper/sections/07_xian.tex')
    # 西安（Delta）成本最优 J 高于 TDINN，海南（Omicron）低一个数量级且退出早于 TDINN 清零
    sx, sh = cmp['xian']['strategies'], cmp['hainan']['strategies']
    assert sx['opt']['J'] > sx['TDINN']['J'] and sx['opt']['t2'] > sx['TDINN']['t_end']
    assert sh['opt']['J'] * 10 < sh['TDINN']['J'] and sh['opt']['t2'] < sh['TDINN']['t_end']
    assert f"{cmp['hainan']['routine_peak_over_eta']:.1f}" == '9.8'
    assert f"{cmp['hainan']['exit_inf_lower'] / 1e6:.2f}" == '0.93'
    for key in ('xian', 'hainan'):
        for law, label in (('TDINN', 'TDINN 控制'), ('opt', '成本最优控制'), ('routine', '常规控制')):
            s = cmp[key]['strategies'][law]
            line = f"{label} & {round(s['peak_I'])} & {round(s['total'])} & {s['t_end']:.2f} & {s['J']:.2f}\\\\"
            assert line in xt, (key, line)
    d8 = text('paper/sections/08_discussion.tex')
    assert '高感染阈值下的每日密接追踪规模与阈值成正比，实践中可能先于医疗资源承载能力触及追踪能力上限' in d8
