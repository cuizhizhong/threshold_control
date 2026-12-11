"""NEW-4bb（N56）：第 7 章按外部意见的核对结论逐句改准；不改定理类陈述、表值、宏与图件。"""
from conftest import SRC

ROOT = SRC.ROOT


def text(rel):
    return (ROOT / rel).read_text(encoding='utf-8')


def test_ch7_wording():
    xt = text('paper/sections/07_xian.tex')
    s72, s73 = xt.split('\\subsection{控制组合}')[1].split('\\subsection{缓解与压制策略的对照}')
    for s in (
        '本节采用西安这一高传播、大人口疫情参数，检验阈值策略所需的干预强度、控制时长、追踪工作量与退出代价',
        '先用 TDINN 方法从西安的病例数据推断接触率与隔离比例的时间序列，再用参数化函数拟合这些序列',
        '仅用最小二乘估计初始感染人数 $I_0$',
        '按 He 等的处理' if (ROOT / 'paper/revision_notes/NEW_4be_terms.md').exists() else '沿用 He 等的病例对应方式',
        '日新增病例与模型拟合结果',
        '西安情景的控制时长远长于基准算例，较低的设计阈值比例（$\\eta/N=0.1\\%$）是主要原因之一',
        ('仅隔离控制截至清零时的总累计感染减少约' if (ROOT / 'paper/revision_notes/NEW_4be_terms.md').exists()
         else '仅隔离控制到清零时间的总累计感染减少约'),
        '仅减少接触仍保留常规的追踪隔离',
        '启动时的易感者人数 $S^*$ 大于 $S_{\\rm sw}$',
        '后段接触率相对 $c_0$ 的最大降幅约为 $28.2\\%$',
        '仅隔离段消失的权重还取决于启动时的易感者人数 $S^*$',
        ('黑色数字标注等高线的 $u_c^*(S)$ 值'
         if (ROOT / 'nr_audit/results/new4bq_phase_uc.json').exists()
         else '黑色数字标注等高线的 $y$ 值'),
        # NEW-4bj（N64）：作者要求 (b) 直接画接触率，不再归一化；NEW-4bm 第 6 节：图注补 (S) 对齐纵轴
        ('(b) 接触率 $c_c^*(S)$'
         if ((ROOT / 'paper/revision_notes/NEW_4bm_proofs.md').exists()
             and '## 6 ' in text('paper/revision_notes/NEW_4bm_proofs.md'))
         else '(b) 接触率 $c_c^*$' if (ROOT / 'paper/figures/new4bj/Main8.pdf').exists()
         else '(b) 归一化接触率 $c_c^*/c_0$'),
        'TDINN 由病例数据重构的干预属于早期压制策略',
        '接触率较常规水平降低了约 $72.2\\%$，隔离比例升至约 $0.974$',
        '每日追踪隔离人数都不少于 $c_0q_0S_c\\eta/N\\approx1.24\\times10^4$',
        '散点为观测累计病例数',
        # 保留的内容
        '有效再生数仍约为 $4.40$', 'TDINN 与阈值策略完成的任务不同',
        '这一差异可以从恢复常规控制所要求的易感者人数来理解',
        '$2.74\\times10^6$ 人降至约 $2.16\\times10^6$ 人', '非隔离感染者人数的峰值约为设计阈值 $\\eta$ 的 $105$ 倍',
        '两类策略的核心区别在于单日接触削减强度与每日追踪规模、维持时长之间的取舍', '清零时间因此延长至一年以上',
    ):
        assert s in xt, s
    for gone in ('意味着什么', '本文采用其表 3 中西安的结果', '各控制的排序由定理', '约 $6.55\\times10^6$',
                 '介于两种单控制之间，成本则最低', '启动状态 $S^*$', '$5.06$ 倍', '基准算例中这三个值',
                 '黑色数字为等值', '实际采取的干预', '持续短', '随易感者减少而放松，但', '足以实施阈值策略',
                 '不是对真实政策年限的预测', '观测累计量', '在 $I$ 首次达到 $\\eta$ 时启动'):
        assert gone not in xt, gone
    assert '每日被追踪隔离的人数为 $cqSI/N$' in s73
    # 第 7.2 节保留单控制的放松（对单控制成立），第 7.3 节不再泛指
    assert '此后两者都随易感者减少而放松' in s72
    # 表值不变
    # NEW-4bl（N66）：表 3 删峰值列，5.06 移到补充 S1
    peak = () if (ROOT / 'nr_audit/results/new4bl_fig4.json').exists() else ('& 5.06\\\\',)
    for v in ('621.97 & 840.66', '170.63 & 389.32', '218.10 & 436.79', *peak):
        assert v in xt, v
    s6 = text('paper/supplement_sections/S6_xian.tex')
    assert '据此说明' not in s6
    if not (ROOT / 'paper/revision_notes/NEW_4bg_supp.md').exists():   # NEW-4bg（N61）删去这一重复
        assert '的下界一致：降低阈值不能把感染降到下界以下' in s6
