"""NEW-4ba（N55）：第 6 章按外部意见的核对结论逐句改准；不改定理类陈述、表值与图件。"""
from conftest import SRC

ROOT = SRC.ROOT


def text(rel):
    return (ROOT / rel).read_text(encoding='utf-8')


def test_ch6_wording():
    ch6 = text('paper/sections/06_numerics.tex')
    # NEW-4bl（N66）：图 4(c) 换成 I(t)，表 1 删峰值列，峰值移到补充 S1
    BL = (ROOT / 'nr_audit/results/new4bl_fig4.json').exists()
    BW = (ROOT / 'nr_audit/results/new4bw_fig2.json').exists()
    s1 = text('paper/supplement_sections/S1_medical.tex')
    for s in (
        '计算采用模型\\eqref{eq:model:full}',
        '默认成本权重取 $w_c=1,w_q=2$',
        '时间轨迹由八阶 Runge--Kutta 方法数值积分得到',
        '各项指标排序与定理~\\ref{thm:joint:comparison}及推论~\\ref{cor:joint:whole-epidemic}一致',
        '该段接触率保持 $c_0$，$S$ 越大下降越快',
        '温和降低接触率（最大降幅约 $19.8\\%$）',
        '(b)、(c)、(d) 中的红色虚线分别为',
        '$r_*<r<\\hat r$',
        '一高一低两个干预组合具有相同的最低单位成本' if BW else '在切换状态，仅隔离控制与一个接触率、隔离比例均较低的组合',
        '接触率相对降幅 $u_c^*(S)=1-c_c^*(S)/c_0$' if BW else '减少接触的归一化强度 $u_c^*(S)=1-c_c^*(S)/c_0$',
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
              '成本权重只通过比值 $r=w_q/w_c$ 影响最优控制',
              '而介于两者之间的组合成本反而更高' if BW else '而介于两者之间的接触率单位成本反而更高',
              *(('右下角插图放大过渡区附近',) if BW else ('黑色数字标注等高线的 $u_c^*(S)$ 值',))):
        assert s in ch6, s
    for gone in ('比较三种控制。表中', '隔离强度降低', '不进入社区', '属于这一档', '内部局部最优的成本',
                 '时间形态', '黑色数字为等值'):
        assert gone not in ch6, gone
    # 第 7.2 节同步
    ch7 = text('paper/sections/07_xian.tex')
    assert '仅隔离控制在这组参数下的成本也接近最小成本' not in ch7
    assert '几乎不损失成本' not in ch7
