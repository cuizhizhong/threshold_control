"""NEW-4az（N54）：第 5 章按外部意见的核对结论逐句改准；陈述只改措辞，标签与数字不变。"""
import re

from conftest import SRC

ROOT = SRC.ROOT
# NEW-4au 追加第 16 节（N49）：第 4、5 章、附录 A.6–A.10 与补充权重结构一节的证明精简
AU16 = '## 16 ' in (ROOT / 'paper/revision_notes/NEW_4au_ch4.md').read_text(encoding='utf-8')
AU16_GONE = {'可以在共同经过的状态上取相同的'}
# NEW-4bk（N65）：第 5 章再审，“有没有仅隔离段”一段重写，S=S_sw 处一阶比较一句删去
BK = (ROOT / 'paper/revision_notes/NEW_4bk_ch5.md').exists()
BK_GONE = {'启动时的易感者人数 $S^*$ 是否大于 $S_{\\rm sw}$', '由式\\eqref{eq:model:Sc}与\\eqref{eq:joint:ssw}', '一阶比较不能判定 $c_0$ 是否局部最优'}
# NEW-4bk 第 5 节：两种单控制成本的闭式改在第 6.1 节指引
if '## 5 ' in (ROOT / 'paper/revision_notes/NEW_4bk_ch5.md').read_text(encoding='utf-8'):
    BK_GONE.add('闭式表达式（附录')
# NEW-4bm 第 5 节：定理 5.1 两条合一，“允许控制 $c_c$ 使 $J$ 达到最小值”改为“达到这一最小值”
BM5 = (ROOT / 'paper/revision_notes/NEW_4bm_proofs.md').exists() and '## 5 ' in (
    ROOT / 'paper/revision_notes/NEW_4bm_proofs.md').read_text(encoding='utf-8')
if BM5:
    BK_GONE.add('允许控制 $c_c$ 使 $J$ 达到最小值')
# 2026-12-01 第 5.2 节精简：命题 5.3 重写为不退化为两种单控制，引导句相应改写
BK_GONE.add('对任意正权重都可以判定')
# NEW-4bq（2026-12-07 作者选 A）：相图改画 u_c^*(S) 并删除命题 5.4（退出附近渐近比例）及其证明
if (ROOT / 'nr_audit/results/new4bq_phase_uc.json').exists():
    BK_GONE.update({'两种归一化强度的渐近比例由权重决定', '下降速度趋于同一个正值', '分别趋于 $2/3$ 与 $1/3$'})
# NEW-4bw（2026-12-14）：第 5.2 节重写为统一概括三类完整结构
if (ROOT / 'nr_audit/results/new4bw_fig2.json').exists():
    BK_GONE.add('在 $(S_c,\\infty)$ 上恰有一次跳变')


def text(rel):
    return (ROOT / rel).read_text(encoding='utf-8')


def test_ch5_wording():
    ch5 = text('paper/sections/05_quadratic_cost.tex')
    for s in (
        '单位时间的成本除以 $S$ 的下降速率',
        r"""\[
\frac{q-q_0}{1-q_0}=1-\frac{c_0S_c}{cS}.
\]""",
        '允许控制 $c_c$ 使 $J$ 达到最小值',
        '启动时的易感者人数 $S^*$ 是否大于 $S_{\\rm sw}$',
        '由式\\eqref{eq:model:Sc}与\\eqref{eq:joint:ssw}',
        '在 $(S_c,\\infty)$ 上恰有一次跳变',
        '两种归一化强度的渐近比例由权重决定',
        '下降速度趋于同一个正值',
        '分别趋于 $2/3$ 与 $1/3$',
        '可以在共同经过的状态上取相同的',
        # 术语一轮
        '闭式表达式（附录',
        '严格递减或先减后增',
        '对任意正权重都可以判定',
        '一阶比较不能判定 $c_0$ 是否局部最优',
        '下面比较不同权重比下的最优接触率与隔离比例，并考察固定权重比时隔离比例随时间的变化',
    ):
        assert s in ch5 or (AU16 and s in AU16_GONE) or (BK and s in BK_GONE), s
    if BM5:
        assert '允许控制 $c_c$ 达到这一最小值' in ch5
    for gone in ('累计预算', 'sec:dom:limits', '高阶小量', '兼容', '阈值只通过系数', '启动状态是否高于',
                 '退出附近的组合则由权重直接决定',
                 '成本单峰', '不作分类', '不需要单峰性', '不依赖 $r\\le r_{\\rm cont}$ 的部分'):
        assert gone not in ch5, gone
    # 第 8 章仍完整说明逐状态分离的限制（NEW-4bc 改写为“逐状态最小化”）
    d = text('paper/sections/08_discussion.tex')
    assert ('逐状态最小化' if (ROOT / 'paper/revision_notes/NEW_4bc_ch8.md').exists() else '逐状态分离') in d
    # 命题 5.5 的证明仍给出阈值经 N/eta 与 S^* 进入成本
    if AU16:   # NEW-4au 第 16 节：两项比较压成一句
        assert '$\\eta$ 增大时 $N/\\eta$ 减小' in ch5 and '$S^*(\\eta)$ 也减小' in ch5
    else:
        assert re.search(r'有 \$N/\\eta_1>N/\\eta_2\$ 与 \$S\^\*\(\\eta_1\)>S\^\*\(\\eta_2\)\$', ch5)
    # 定理类陈述的列表项不再以分号收尾
    for env in re.findall(r'\\begin\{(?:theorem|proposition)\}(.*?)\\end\{(?:theorem|proposition)\}', ch5, re.S):
        items = [i.strip() for i in env.split('\\item')[1:]]
        if not items:
            continue
        last = items[-1].split('\\end{enumerate}')[0].strip()
        assert not last.endswith('；'), last[-30:]
