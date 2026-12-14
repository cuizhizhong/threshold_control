"""NEW-4bb（N56）：第 7 章按外部意见的核对结论逐句改准；不改定理类陈述、表值、宏与图件。"""
from conftest import SRC

ROOT = SRC.ROOT
BV = (ROOT / 'nr_audit/results/new4bv/xian_theta_delta1p8.json').exists()
BW = (ROOT / 'nr_audit/results/new4bw_fig2.json').exists()


def text(rel):
    return (ROOT / rel).read_text(encoding='utf-8')


def test_ch7_wording():
    xt = text('paper/sections/07_xian.tex')
    s6 = text('paper/supplement_sections/S6_xian.tex')
    for s in (
        '本节采用 He 等\\cite{He2023TDINN}给出的五次中国实际疫情参数，检验阈值策略在真实传播参数下的干预时长、措施组合与防控代价',
        '2021 年 Delta 三城与 2022 年 Omicron 两省的控制时长相差约一个数量级',
        '每隔离 $1$ 名感染者约伴随隔离 $\\frac{1-\\beta}{\\beta}\\approx5.7$ 名未感染者' if BW
        else '每隔离一名感染者就伴随隔离 $\\frac{1-\\beta}{\\beta}\\approx5.7$ 名未感染者',
        'TDINN 控制为将有效再生数压至 $1$ 以下' if BW
        else '接触率较常规水平分别降低了约 $72.2\\%$（西安）与 $56.9\\%$（海南），隔离比例分别升至约 $0.974$ 与 $0.989$',
        '降低阈值能压低峰值并拉长控制期，却无法把累计感染降至该下界以下',
        '常规峰值约为设计阈值 $\\eta$ 的 $83$ 倍' if BW else '常规控制峰值约为设计阈值 $\\eta$ 的 $83$ 倍',
        '清零时间延至一年以上' if BW else '清零时间延长至一年以上',
    ):
        assert s in xt, s
    for s in (
        '五地区观测窗口内的日新增病例与模型拟合结果',
        '(a)(b) 西安、(c)(d) 扬州和 (e)(f) 广州',
        '(g)(h) 海南和 (i)(j) 新疆',
        '仅部分日期有分类观测值',
        '仅隔离控制截至清零时的总累计感染减少约',
        '后段最大接触降幅约 $28.2\\%$',
        '黑色数字标注等高线的 $u_c^*(S)$ 值',
        '(b) 接触率 $c_c^*(S)$',
        '493.55 & 695.67', '135.54 & 337.66', '173.28 & 375.40',
    ):
        assert s in s6, s
    for gone in ('意味着什么', '本文采用其表 3 中西安的结果', '各控制的排序由定理', '约 $6.55\\times10^6$',
                 '介于两种单控制之间，成本则最低', '启动状态 $S^*$', '$5.06$ 倍', '基准算例中这三个值',
                 '黑色数字为等值', '实际采取的干预', '持续短', '随易感者减少而放松，但', '足以实施阈值策略',
                 '不是对真实政策年限的预测', '观测累计量', '在 $I$ 首次达到 $\\eta$ 时启动'):
        assert gone not in xt, gone
    assert '据此说明' not in s6
