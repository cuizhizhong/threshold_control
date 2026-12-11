"""四条自由控制轨迹与相应模型中论文采用的二次成本阈值策略。"""
import json

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

from references import ETA, P, RESULTS

plt.rcParams.update({'font.family':'sans-serif','font.sans-serif':['Microsoft YaHei','SimHei','DejaVu Sans'],
                     'axes.unicode_minus':False,'mathtext.fontset':'stix','pdf.fonttype':42,
                     'axes.spines.top':False,'axes.spines.right':False,'font.size':10})
STYLES = [('reference','论文阈值策略（二次成本）','#555555',(0,(4,2)),1.25),
          ('quadratic','自由控制 · 二次成本','#b94916','-',1.75),
          ('linear','自由控制 · 线性成本','#006da0','-',1.55)]


def read(name):
    return np.genfromtxt(RESULTS/name,delimiter=',',names=True)


def draw(model, summary):
    title = '正文模型' if model=='main' else '平均隔离 14 天后解除隔离'
    fig,axs = plt.subplots(3,2,figsize=(9.1,6.9),sharex='col',sharey='row',
                           gridspec_kw={'width_ratios':[2.15,1],'height_ratios':[1.2,1,1]})
    fig.subplots_adjust(left=.09,right=.98,top=.837,bottom=.09,hspace=.21,wspace=.12)
    fig.suptitle(title,x=.09,y=.985,ha='left',fontsize=15,fontweight='bold')
    lines = []
    linear_data = None
    for key,label,color,ls,lw in STYLES:
        name = f'{model}_reference.csv' if key=='reference' else f'{model}_{key}_trajectory.csv'
        dat = read(name)
        if key=='linear': linear_data = dat
        for ax_col in axs.T:
            for ax,ys in zip(ax_col,[dat['I'],P.c0*(1-dat['uc']),P.q0+(1-P.q0)*dat['uq']]):
                line, = ax.plot(dat['t'],ys,color=color,ls=ls,lw=lw,label=label)
        lines.append(line)
    fig.legend(lines,[s[1] for s in STYLES],loc='upper left',bbox_to_anchor=(.08,.948),
               frameon=False,ncol=3,fontsize=9.2,handlelength=2.8)
    axs[0,0].set_title('干预期间及退出后',fontsize=10,pad=6)
    axs[0,1].set_title('完整的 90 天计算窗口',fontsize=10,pad=6)
    for i,(label,lim) in enumerate(zip(['非隔离感染者 $I$（人）','接触率 $c$（天$^{-1}$）','隔离比例 $q$'],
                                       [(-1,43),(7.45,10.25),(-.05,1.07)])):
        axs[i,0].set_ylabel(label)
        axs[i,0].set_ylim(*lim)
        for ax in axs[i]:
            ax.grid(axis='y',alpha=.19,lw=.65)
            ax.tick_params(length=3,color='#777777')
            ax.spines[['bottom','left']].set_color('#aaaaaa')
        axs[i,1].tick_params(axis='y',labelleft=False)
    # 接触率下限随实际论文参照调整，避免裁切。
    ref = read(f'{model}_reference.csv')
    qc = read(f'{model}_quadratic_trajectory.csv')
    axs[1,0].set_ylim(min(P.c0*(1-ref['uc']).min(),P.c0*(1-qc['uc']).min())-.4,10.3)
    for ax in axs[0]:
        ax.axhline(ETA,color='#955466',ls=':',lw=.85,zorder=.4)
    axs[0,0].text(.985,.965,r'$\eta=38.15$',ha='right',va='top',transform=axs[0,0].transAxes,color='#814254')
    for ax in axs[2]:
        ax.set_xlabel('自疫情初始时刻起的时间（天）')
    xmax = 16 if model=='main' else 32
    axs[2,0].set_xlim(0,xmax)
    axs[2,1].set_xlim(0,90)
    axs[2,1].set_xticks([0,30,60,90])
    # 在同一感染面板放大线性方案的退出与后续峰，以便看清解除隔离模型中不足一人的落差。
    v = summary[f'{model}_linear']
    inset = axs[0,0].inset_axes([.53,.13,.43,.43])
    inset.set_facecolor('#fbfcfc')
    inset.plot(linear_data['t'],linear_data['I'],color=STYLES[2][2],lw=1.2)
    inset.axhline(ETA,ls=':',color='#955466',lw=.75)
    for t,i in [(v['t_off'],v['off_I']),(v['post_peak_t'],v['post_peak'])]:
        inset.plot(t,i,'o',ms=3,color=STYLES[2][2])
    depth = ETA-v['off_I']
    inset.set_xlim(v['flat_arcs'][0]['end']-.35,v['post_peak_t']+.55)
    inset.set_ylim(v['off_I']-.16*depth,ETA+.2*depth)
    inset.set_yticks([np.floor(v['off_I']*10)/10,ETA])
    inset.tick_params(labelsize=6.4,length=2,pad=1)
    inset.set_title('线性成本下退出与随后峰值',fontsize=7.1,pad=1.5)
    for ext in ['pdf','png']:
        fig.savefig(RESULTS/f'{model}_comparison.{ext}',dpi=200,facecolor='white')
    plt.close(fig)


if __name__=='__main__':
    summary = json.loads((RESULTS/'summary.json').read_text())
    for model in ['main','return14']:
        draw(model,summary)
