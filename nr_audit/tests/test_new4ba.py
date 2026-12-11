"""NEW-4ba（N55）：第 6 章按外部意见的核对结论逐句改准；不改定理类陈述、表值与图件。"""
from conftest import SRC

ROOT = SRC.ROOT


def text(rel):
    return (ROOT / rel).read_text(encoding='utf-8')


def test_ch6_wording():
    ch6 = text('paper/sections/06_numerics.tex')
    # NEW-4bl（N66）：图 4(c) 换成 I(t)，表 1 删峰值列，峰值移到补充 S1
    BL = (ROOT / 'nr_audit/results/new4bl_fig4.json').exists()
    s1 = text('paper/supplement_sections/S1_medical.tex')
    for s in (
        '计算采用模型\\eqref{eq:model:full}',
        '比较三种控制时，成本权重取默认值',
        '对每个 $S$，比较允许区间端点与式\\eqref{eq:joint:stationary}区间内实根的函数值',
        '将预先算出的控制代入模型\\eqref{eq:model:full}，用八阶 Runge--Kutta 方法数值积分得到',
        # NEW-4au 追加第 22 节（N49）：控制时长的排序由定理(i) 给出，引用不再限于 (iii)
        '与 $\\Delta S_q$ 排序与定理~\\ref{thm:joint:comparison}' + ('' if '推论 4.4（陈述变化，作者决定）' in text('paper/revision_notes/NEW_4au_ch4.md') else '(iii)')
        + '及推论~\\ref{cor:joint:whole-epidemic}一致',
        '启动时的易感者人数 $S^*$ 大于 $S_{\\rm sw}$',
        '该段 $c=c_0$，$S$ 越大，下降越快',
        '接触率相对 $c_0$ 的最大降幅约为 $19.8\\%$',
        *(() if BL else ('被追踪的新感染者直接进入 $I_q$', '成本最优控制的峰值出现在转入两者并用后不久')),
        '$I+I_q$ 公共上界',
        '(b)、(c)、(d) 中的红色虚线分别为',
        '$r_*<r<\\hat r$' if (ROOT / 'paper/revision_notes/NEW_4bi_notation.md').exists() else '$r_{\\rm cont}<r<\\hat r$',   # NEW-4bi（N63）
        '$r>\\hat r$ 且仍有仅隔离段时，切换提前发生',
        '在切换状态，仅隔离控制与一个接触率、隔离比例均较低的组合',
        '跳变位置的闭式表达式见补充材料',
        ('减少接触的归一化强度 $u_c^*(S)=1-c_c^*(S)/c_0$'
         if (ROOT / 'nr_audit/results/new4bq_phase_uc.json').exists()
         else r'在 $S_c$ 一端的 $r$ 值因而趋于 $\frac{y}{1-y}$'),
        # 保留的说明
        '$\\nrCostRcontBase$', '$\\nrCostRhatBase$',
    ):
        assert s in ch6, s
    for gone in ('用来演示解析结果', '名义模型', '有限个网格点', '这一排序同时决定', '启动状态 $S^*$ 高于',
                 '接触减少的幅度不大', '分别约为 $1.92$', '对所有控制都成立的上界', '红色虚线依次为',
                 '可以直接判断', '几乎不损失成本', 'r\\le\\hat r$（', '闭式、各转折的括区', '趋于水平线'):
        assert gone not in ch6, gone
    # 表值不变
    for v in ('& 7.75 &',) + (('& 2.12\\\\',) if BL else ('1.92\\\\', '1.89\\\\', '1.02\\\\', '& 2.12 &')):
        assert v in ch6, v
    if BL:
        assert '$1.02$、$1.92$ 与 $1.89$' in s1
        assert 'max_t(I+I_q)' not in ch6 and '重症床位' not in ch6
    # 术语一轮
    for s in ('基准参数下，成本最低的控制并非最快（表~\\ref{tab:joint:compare}）', '维持阈值所需的隔离比例降低',
              *(() if BL else ('这些感染者不参与社区传播',)), '两种权重只通过其比值 $r=w_q/w_c$ 影响最优控制',
              '而介于两者之间的接触率单位成本更高', '跳降至该组合',
              '接触率的变化则因权重而异',
              ('黑色数字标注等高线的 $u_c^*(S)$ 值'
               if (ROOT / 'nr_audit/results/new4bq_phase_uc.json').exists()
               else '黑色数字标注等高线的 $y$ 值')):
        assert s in ch6, s
    for gone in ('比较三种控制。表中', '隔离强度降低', '不进入社区', '属于这一档', '内部局部最优的成本',
                 '时间形态', '黑色数字为等值'):
        assert gone not in ch6, gone
    # 第 7.2 节同步
    ch7 = text('paper/sections/07_xian.tex')
    assert '仅隔离控制在这组参数下的成本也接近最小成本' not in ch7
    assert '几乎不损失成本' not in ch7
