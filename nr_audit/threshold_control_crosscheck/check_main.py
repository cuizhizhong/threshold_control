"""求解完成后，才在相同 S 上调用正文的逐状态最优律进行比较。"""
import csv
import json

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

from compare import replay
from threshold import AUDIT, BASE, OUT, parameters
from state_integrals import Policy

FILES={2:'base_main_quadratic_n1280_seed1',3.17:'base_main_quadratic_r3p17_movable1120',
       5:'base_main_quadratic_r5_movable1120'}


def main():
    refs=json.loads((AUDIT/'results/new4br_s6_trajectories.json').read_text(encoding='utf-8'))
    refs={e['r']:e for e in refs['trajectories']}
    rows=[]
    plt.rcParams.update({'font.sans-serif':['Microsoft YaHei','DejaVu Sans'],'axes.unicode_minus':False,
                         'pdf.fonttype':42,'font.size':9,'axes.spines.top':False,'axes.spines.right':False})
    fig,axes=plt.subplots(2,3,figsize=(10,6),sharex='col',sharey='row')
    fig.subplots_adjust(left=.07,right=.98,bottom=.12,top=.83,wspace=.14,hspace=.17)
    for column,(weight,name) in enumerate(FILES.items()):
        a=json.loads((OUT/(name+'.json')).read_text())
        assert a['success']
        p=parameters('base','main')
        p['wq']=weight
        checked=replay(f'main_r{weight:g}',a,p)
        lam=np.array(a['lam'])
        z=np.array(a['s'])/p['sc']
        grid=np.asarray(a.get('grid',np.linspace(0,a['duration'],len(lam)+1)))
        dt=np.diff(grid)
        prior=refs[weight]
        theory=Policy(BASE,'opt',wc=1,wq=weight)
        # 常分配段内 S/Sc 的精确表达式。数值律和理论律均在同一状态取值。
        def at(frac):
            k=BASE.c0*BASE.eta_N*dt*frac
            integral=k.copy()
            mask=lam>1e-13
            integral[mask]=-np.expm1(-lam[mask]*k[mask])/lam[mask]
            return z[:-1]-(1-BASE.z_bar+lam*(z[:-1]-1))*integral
        def pair(zz,ll):
            x=(1+ll*(zz-1))/zz
            return BASE.c0*x,1-(1-BASE.q0)/(zz*x)
        def theoretical(zz):
            x=np.array([theory.x(float(v)) for v in zz])
            return BASE.c0*x,1-(1-BASE.q0)/(zz*x)
        rmse=np.zeros(2)
        for t,w in zip([.5-np.sqrt(15)/10,.5,.5+np.sqrt(15)/10],[5/18,4/9,5/18]):
            zz=at(t)
            error=np.array(pair(zz,lam))-np.array(theoretical(zz))
            rmse+=w*(error**2)@dt/a['duration']
        mid=at(.5)
        resolved=np.flatnonzero(1-lam>1e-3)
        i=resolved[0]
        # 连续切换时，用最先可辨认的两个内点做一次局部外推至 lambda=1。
        left_c,left_q=pair(z[1:-1],lam[:-1])
        right_c,right_q=pair(z[1:-1],lam[1:])
        jump_i=int(np.argmax(left_c-right_c))
        bp=[b for b in prior['breakpoints'] if not b['continuous']]
        continuous=[b for b in prior['breakpoints'] if b['continuous']]
        cont=float(mid[i]+(1-lam[i])*(mid[i+1]-mid[i])/(lam[i+1]-lam[i])) if continuous else None
        row=dict(r=weight,J_OpenOCL=checked['J2'],J_theory=prior['J'],J_abs_diff=abs(checked['J2']-prior['J']),
                 dt_OpenOCL=a['duration'],dt_theory=prior['dt'],RMS_c=float(np.sqrt(rmse[0])),
                 RMS_q=float(np.sqrt(rmse[1])),max_adjacent_c_drop=float(left_c[jump_i]-right_c[jump_i]),
                 continuous_z_OpenOCL=cont,continuous_z_theory=continuous[0]['z'] if continuous else None,
                 jump_z_OpenOCL=float(z[jump_i+1]) if bp else None,jump_z_theory=bp[0]['z'] if bp else None,
                 jump_c_before=float(left_c[jump_i]) if bp else None,jump_c_after=float(right_c[jump_i]) if bp else None,
                 jump_q_before=float(left_q[jump_i]) if bp else None,jump_q_after=float(right_q[jump_i]) if bp else None,
                 J_rel_diff=abs(checked['J2']/prior['J']-1),
                 platform_error_people=checked['max_platform_abs_error_people'],
                 post_excess_people=checked['post_excess_people'])
        assert row['J_abs_diff']<1e-6 and (not bp or abs(row['jump_z_OpenOCL']-bp[0]['z'])<5e-5),row
        rows.append(row)
        print(row,flush=True)
        breaks=[b['z'] for b in prior['breakpoints']]
        theo_z=np.unique(np.r_[np.linspace(1,z[0],700),np.linspace(2.255,2.27,251),
                              np.array(breaks)-1e-10,np.array(breaks)+1e-10])
        tc,tq=theoretical(theo_z)
        nz=np.column_stack((z[:-1],z[1:])).ravel()
        nc,nq=pair(nz,np.repeat(lam,2))
        for ax,ty,ny in zip(axes[:,column],[tc,tq],[nc,nq]):
            ax.plot(theo_z,ty,color='#1c5270',lw=2.2,label='正文逐状态最优律')
            ax.plot(nz,ny,color='#d26932',lw=1.2,ls=(0,(4,3)),label='OpenOCL 时间配点')
            ax.set_xlim(4.08,.98)
            ax.grid(axis='y',alpha=.2)
        axes[0,column].set_title(f'$r={weight:g}$',fontsize=12)
        axes[1,column].set_xlabel('$S/S_c$  （时间向右）')
        if weight==3.17:
            ax=axes[0,column].inset_axes([.075,.12,.415,.43])
            ax.plot(theo_z,tc,color='#1c5270',lw=1.7)
            ax.plot(nz,nc,color='#d26932',lw=1.1,ls='--')
            ax.set_xlim(2.269,2.258)
            ax.set_ylim(7.5,10.14)
            ax.set_xticks([2.267,2.262,2.259]); ax.tick_params(labelsize=6.5)
    axes[0,0].set_ylabel('接触率 $c$（天$^{-1}$）')
    axes[1,0].set_ylabel('隔离比例 $q$')
    fig.suptitle('阈值策略下三种权重的最优控制',fontsize=15,y=.985)
    fig.legend(*axes[0,0].get_legend_handles_labels(),loc='upper center',bbox_to_anchor=(.5,.94),
               ncol=2,frameon=False)
    for ext in ['pdf','png']:
        fig.savefig(OUT/f'main_three_weights.{ext}',dpi=180)
    plt.close(fig)
    with (OUT/'main_three_weights.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0]); w.writeheader(); w.writerows(rows)


if __name__=='__main__':
    main()
