"""NEW-4be（N59）：第 7、8 章措辞一轮，11 处搭配与省略写准；不改陈述、宏与数字。"""
from conftest import SRC

ROOT = SRC.ROOT
BW = (SRC.HERE / 'results/new4bw_fig2.json').exists()


def text(rel):
    return (ROOT / rel).read_text(encoding='utf-8')


def test_ch7_ch8_terms():
    x = text('paper/sections/07_xian.tex')
    s6 = text('paper/supplement_sections/S6_xian.tex')
    d = text('paper/sections/08_discussion.tex')
    assert 'TDINN 控制 & 153 & 2106 & 45.29' in x
    for s in ('仅隔离控制截至清零时的总累计感染', '仅隔离段消失权重约为 $\\nrWtXianBToCApx$'):
        assert s in s6, s
    for s in (
        ('相对仅隔离控制所省成本则有限' if BW else '成本最优控制的成本只比仅隔离控制低约'),
        ('若更看重缩短控制期或减少感染，直接采用仅隔离控制增加的成本不大' if BW else '若更看重缩短控制时长或减少累计感染，采用仅隔离控制增加的成本不大'),
        '利用 $S$ 的严格下降对各控制排序', '仅隔离控制较大的感染优势主要依赖隔离易感者在清零前不返回社区',
        '以 $I=1$ 为确定性清零标准' if BW else '以 $I=1$ 为确定性清零标准。',
    ):
        assert s in d, s
    for gone in ('外部参照', '病例对应方式', '到清零时间的总累计', '西安约为', '把感染者压到清零终点',
                 '这些长时结果把'):
        assert gone not in x, gone
    for gone in ('看重控制时长或感染时', '状态参数化', '在这两组比较中', '操作性终点'):
        assert gone not in d, gone
