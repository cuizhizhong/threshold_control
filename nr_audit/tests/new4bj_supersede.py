"""NEW-4bj（N64）：全套图件统一 Times New Roman／STIX 与纸面字号后，正式引用改为 figures/new4bj/。

被取代的图件、历史收据与原测试断言只读保留；原断言改为“原引用仍在，或已被 NEW-4bj 的同名图件取代”。
取代成立须同时满足：NEW-4bj 收据登记了该图、登记的 SHA-256 与现文件一致、稿件实际引用 new4bj 路径。
"""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RECEIPT = ROOT / 'nr_audit/results/new4bj_figures.json'
NEW4BL = ROOT / 'nr_audit/results/new4bl_fig4.json'    # NEW-4bl（N66）：图 4(c) 换成 I(t)，取代 new4bj 的图 4
NEW4BN = ROOT / 'nr_audit/results/new4bn_fig5.json'    # NEW-4bn：图 5(a) 改刻度、去水平权重线，取代 new4bj 的图 5
NEW4BN7 = ROOT / 'nr_audit/results/new4bn_fig7.json'   # NEW-4bn：图 7 同样改，取代 new4bj 的图 7
NEW4BO6 = ROOT / 'nr_audit/results/new4bo_fig6.json'   # NEW-4bo：图 6(b) 调右边距，取代 new4bj 的图 6
NEW4BP = ROOT / 'nr_audit/results/new4bp_icum.json'    # NEW-4bp：总累计感染改记 I_cum，取代 5 幅 new4bj 图件
NEW4BQ = ROOT / 'nr_audit/results/new4bq_phase_uc.json'  # NEW-4bq：图 5、图 7、补充图 S6 改画 u_c^*(S)
NEW4BS = ROOT / 'nr_audit/results/new4bs_phase_insets.json'  # NEW-4bs：图 5、图 7 加入右下角放大插图，退出单独旧图 S5（S6.pdf）
NEW4BU = ROOT / 'nr_audit/results/new4bu_fig8.json'  # 图 8 累计病例取各日的右端点
RETIRED_SINGLE_CONTROL_FIGURES = {
    'S2': 'fig:sup:eta-summary',
    'S4': 'fig:scenario1_heatmaps_c0_eta',
}

# 旧图件（相对 paper/）→ NEW-4bj 图名
OLD_TO_NEW = {
    'figures/new4aj/Fig1_combined.pdf': 'Fig1_combined',
    'figures/optimal_control_with_quarantine_panels.pdf': 'Fig2',
    'figures/new4r/threshold_tradeoff.pdf': 'threshold_tradeoff',
    'figures/new4at/joint_compare_baseline.pdf': 'joint_compare_baseline',
    'figures/new4t/Main6.pdf': 'Main6',
    'figures/new4p/joint_phase_baseline.pdf': 'Main6',
    'figures/new4p/xian_observed_fit.pdf': 'xian_observed_fit',
    'figures/new4ap/Main8.pdf': 'Main8',
    'figures/new4al/Main8.pdf': 'Main8',
    'figures/new4w/Main8.pdf': 'Main8',
    'figures/new4t/Main8.pdf': 'Main8',
    'figures/new4p/xian_joint.pdf': 'Main8',
    'figures/new4w/xian_strategy_process.pdf': 'xian_strategy_process',
    'figures/new4p/xian_strategy_process.pdf': 'xian_strategy_process',
    'figures/new4al/S1.pdf': 'S1', 'figures/new4t/S1.pdf': 'S1',
    'figures/new4al/S2.pdf': 'S2', 'figures/new4t/S2.pdf': 'S2',
    'figures/new4t/S3.pdf': 'S3',
    'figures/new4t/S4.pdf': 'S4',
    'figures/new4bi/S6.pdf': 'S6', 'figures/new4t/S6.pdf': 'S6',
}


def _superseded_by(receipt, tex, path):
    """核对收据中两版图件的字节以及稿件实际引用的新路径。"""
    if not receipt.exists():
        return False
    rec = json.loads(receipt.read_text(encoding='utf-8'))
    ok = all(hashlib.sha256((ROOT / p).read_bytes()).hexdigest() == h for p, h in (
        (rec['output']['pdf'], rec['output']['sha256']), (rec['superseded']['path'], rec['superseded']['sha256'])))
    return ok and f'{{{path}}}' in tex


def fig4_superseded_by_new4bl(tex):
    return _superseded_by(NEW4BL, tex, 'figures/new4bl/joint_compare_baseline.pdf')


def fig5_superseded_by_new4bn(tex):
    return _superseded_by(NEW4BN, tex, 'figures/new4bn/Main6.pdf')


def fig7_superseded_by_new4bn(tex):
    return _superseded_by(NEW4BN7, tex, 'figures/new4bn/Main8.pdf')


def fig6_superseded_by_new4bo(tex):
    return _superseded_by(NEW4BO6, tex, 'figures/new4bo/xian_observed_fit.pdf')


def fig_superseded_by_new4bp(name, tex):
    """核对 new4bj、new4bp 两版图件，以及稿件现行引用。"""
    if not NEW4BP.exists():
        return False
    rec = json.loads(NEW4BP.read_text(encoding='utf-8'))['figures'].get(name)
    if rec is None:
        return False
    ok = all(hashlib.sha256((ROOT / p).read_bytes()).hexdigest() == h for p, h in (
        (rec['output']['pdf'], rec['output']['sha256']), (rec['superseded']['path'], rec['superseded']['sha256'])))
    if ok and name == 'xian_strategy_process' and _superseded_by(NEW4BU, tex, f'figures/new4bu/{name}.pdf'):
        return True
    return ok and f'{{figures/new4bp/{name}.pdf}}' in tex


def fig_superseded_by_new4bq(name, tex):
    """NEW-4bq：Main6、Main8、S6 改画 u_c^*(S)，被取代图件字节未变且稿件引用 new4bq 路径。"""
    if not NEW4BQ.exists():
        return False
    rec = json.loads(NEW4BQ.read_text(encoding='utf-8'))['figures'].get(name)
    if rec is None:
        return False
    pairs = [(rec['output']['pdf'], rec['output']['sha256']),
             (rec['superseded']['path'], rec['superseded']['sha256'])]
    if 'superseded_new4bj' in rec:
        pairs.append((rec['superseded_new4bj']['path'], rec['superseded_new4bj']['sha256']))
    ok = all(hashlib.sha256((ROOT / p).read_bytes()).hexdigest() == h for p, h in pairs)
    return ok and f'{{figures/new4bq/{name}.pdf}}' in tex


def fig_superseded_by_new4bs(name, tex):
    """NEW-4bs：Main6、Main8 加入转折区局部放大插图，被取代图件字节未变且稿件引用 new4bs 路径。"""
    if not NEW4BS.exists():
        return False
    rec = json.loads(NEW4BS.read_text(encoding='utf-8'))['figures'].get(name)
    if rec is None:
        return False
    pairs = [(rec['output']['pdf'], rec['output']['sha256']),
             (rec['superseded']['path'], rec['superseded']['sha256'])]
    if 'superseded_new4bj' in rec:
        pairs.append((rec['superseded_new4bj']['path'], rec['superseded_new4bj']['sha256']))
    ok = all(hashlib.sha256((ROOT / p).read_bytes()).hexdigest() == h for p, h in pairs)
    return ok and f'{{figures/new4bs/{name}.pdf}}' in tex


def s6_removed_by_new4bs(tex):
    """NEW-4bs：单独补充图 S5（S6.pdf，fig:sup:phase-detail）由正文图 5/7 插图取代，历史文件只读保留。"""
    if not NEW4BS.exists():
        return False
    ret = json.loads(NEW4BS.read_text(encoding='utf-8')).get('retired_figures', {}).get('S6')
    if ret is None:
        return False
    ok = all(hashlib.sha256((ROOT / p).read_bytes()).hexdigest() == h for p, h in ret['archived_pdfs'].items())
    return ok and f"\\label{{{ret['label']}}}" not in tex and 'S6.pdf' not in tex


def assert_single_control_figure_retired(name, tex):
    """核对已移出补充材料的扫描图没有残留的标签、引用或插图路径。"""
    assert RETIRED_SINGLE_CONTROL_FIGURES[name] not in tex
    assert f'/{name}.pdf}}' not in tex


def superseded(old, tex):
    """old 可带或不带 paper/ 前缀；tex 为应引用该图的稿件文本。"""
    old = old.replace(chr(92), '/').removeprefix('paper/')
    name = OLD_TO_NEW.get(old)
    if name is None or not RECEIPT.exists():
        return False
    if name == 'joint_compare_baseline' and fig4_superseded_by_new4bl(tex):
        return True
    if name == 'Main6' and (fig_superseded_by_new4bs('Main6', tex) or fig_superseded_by_new4bq('Main6', tex) or fig5_superseded_by_new4bn(tex)):
        return True
    if name == 'Main8' and (fig_superseded_by_new4bs('Main8', tex) or fig_superseded_by_new4bq('Main8', tex) or fig7_superseded_by_new4bn(tex)):
        return True
    if name == 'S6' and (fig_superseded_by_new4bq('S6', tex) or s6_removed_by_new4bs(tex)):
        return True
    if name == 'S4' and fig_superseded_by_new4bq('S4', tex):
        return True
    if name == 'xian_observed_fit' and fig6_superseded_by_new4bo(tex):
        return True
    if fig_superseded_by_new4bp(name, tex):
        return True
    rec = json.loads(RECEIPT.read_text(encoding='utf-8'))['figures'].get(name)
    if rec is None:
        return False
    pdf = ROOT / rec['output']['pdf']
    return (hashlib.sha256(pdf.read_bytes()).hexdigest() == rec['output']['sha256']
            and f'{{figures/new4bj/{name}.pdf}}' in tex)
