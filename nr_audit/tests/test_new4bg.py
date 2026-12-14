"""NEW-4bg（N61）：补充材料按外部意见改准；上集性引理补 S>S_c，r̂ 命题在 S_sw 处换为直接恒等式；数值与标签不变。"""
import sympy as sp

from conftest import SRC

ROOT = SRC.ROOT
SUP = ROOT / 'paper/supplement_sections'
BV = (ROOT / 'nr_audit/results/new4bv/xian_theta_delta1p8.json').exists()


def text(name):
    return (SUP / name).read_text(encoding='utf-8')


def test_rhat_identity():
    p, z, r = sp.symbols('p zeta r', positive=True)
    b = z * (3 - z) / 2                      # zeta_sw^2 - 3 zeta_sw + 2b = 0
    G = lambda pp, zz: ((1 - pp / zz)**2 + r * (1 - 1 / pp)**2) / (pp - b)
    a = z / (z - 1)
    rhs = (z - p)**2 / (z**2 * p**2 * (p - b)) * ((p - a)**2 + (a**2 - r) * (2 * (z - 1) * p / z - 1))
    assert sp.simplify(G(p, z) - G(z, z) - rhs) == 0


def test_supplement_wording():
    s1, s2, s3 = text('S1_medical.tex'), text('S2_single_control.tex'), text('S5_weight_structure.tex')
    s4, s5, s6 = text('S6_xian.tex'), text('S7_return.tex'), text('S8_numerics.tex')
    main3 = (ROOT / 'paper/sections/03_single_control.tex').read_text(encoding='utf-8')
    checks = [
        (s1, '乘以平均停留时间 $1/\\delta_q$' if '模型没有单设住院与重症监护仓室。' in s1 else '乘以感染者在该仓室中的平均停留时间 $1/\\delta_q$'),
        (s1, '在控制期只有数天至数周的基准算例和 Omicron 情景中，社区易感者在 $I_q$ 充分累积前已明显下降，该上界偏宽' if BV
         else '在基准算例中偏宽，因为仅隔离控制的控制时长只有数天' if (ROOT / 'nr_audit/results/new4bl_fig4.json').exists()
         else '所得峰值与上界 $\\kappa_I\\approx4.42$ 相距较大'),
        (s2, '常规峰值趋于 $\\eta$'), (s2, '左侧至少一处为正、右侧至少一处为负'),
        (s3, '设 $w_c,w_q>0$ 且 $S>S_c$。'), (s3, '证明中的右端点导数公式'), (s3, r'a=\frac{\zeta_{\rm sw}}{\zeta_{\rm sw}-1}=\sqrt{\hat r}'),
        (s3, '位于允许区间内部的最优接触率 $c$ 是五次' + ('多项式 $\\Phi(S,\\cdot)$' if (ROOT / 'paper/revision_notes/NEW_4bm_proofs.md').exists() else '驻点方程的根')),
        (s4, '统一采用 2021 年分省每 10 万人重症监护床位数' if BV else '分别纳入 $580$ 例和 $651$ 例成人确诊者'),
        (s4, '2021 年 Delta 疫情取全人群重症比例 $1.8\\%$' if BV else '按全国的床位密度换算'),
        (s5, '$\\omega>0$ 时，隔离易感者的停留时间'), (s5, '未感染接触者的隔离与解除隔离只在'),
        (s5, '三种未重新优化的控制'),
        (s6, '正文模型\\eqref{eq:model:full}的求解器设置'), (s6, '以 $\\ln(I/N)$ 为变量积分'), (s6, '退出按预先计算的控制时长执行'),
        (s6, '在每个网格局部极小点相邻的区间内作有界一维最小化'), (s6, '包括 TDINN 与常规控制在内'),
    ]
    for src, s in checks:
        assert s in src, s
    gone = [
        (s1, '与 Angulo 等的处理相同'), (s1, '末列为 $5.06$'), (s2, '$\\eta$ 趋于常规峰值'), (s2, '黑色数字为等值'),
        (s2, '是正文图~\\ref{fig:scenario1_summary_eta}的完整扫描'), (s3, '括区'), (s3, '上集性'), (s3, 'K(p)='),
        (s3, '最优选择本身是五次方程的根'), (s4, '0.001$ 即 $0.1\\%$'), (s4, '下界一致'),
        (s5, '回放核验'), (s5, '固定控制律'), (s5, '改变的是量级'),
        (s6, '感染分量按其自然对数积分'), (s6, '网格值低于根法值即视为漏根'), (s6, '各片'),
        (main3, '低阈值下的渐近行为'),
    ]
    for src, s in gone:
        assert s not in src, s
    for lab in ('lem:sup:upper-set', 'prop:sup:rhat', 'prop:sup:jump',
                'sec:sup:threshold-scale', 'eq:return:U', 'tab:sup:convergence'):
        assert any(('\\label{' + lab + '}') in t for t in (s3, s4, s5, s6)), lab
