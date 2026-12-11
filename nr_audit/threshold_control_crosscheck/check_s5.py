"""复核 S5 两种优化目标、三个参照策略和表中的显示精度。"""
import csv
import json
import re

import numpy as np
from compare import replay
from threshold import AUDIT, OUT, BASE, XIAN, controls, integrate, parameters, rhs, start
from state_integrals import Policy


def fixed(p,case,law):
    pre=start(p)
    y=pre.y[:,-1]
    t1=pre.t[-1]
    par=BASE if case=='base' else XIAN.with_(eta=.001*XIAN.N)
    policy=Policy(par,'opt') if law=='opt_noreturn' else None
    def control(z):
        if policy is None:
            return controls(p,z,float(law=='q_only'))
        x=policy.x(max(1.,z/p['sc']))
        return p['c0']*x,1-(1-p['q0'])*p['sc']/(x*z)
    def exit_event(t,y):
        return y[0]-p['sc']
    exit_event.direction,exit_event.terminal=-1,True
    sol=integrate(lambda t,y:rhs(p,y,*control(y[0])),(t1,t1+6000),y,events=exit_event,max_step=2.)
    assert len(sol.t_events[0])==1
    t2=sol.t[-1]
    endpoint=sol.y[:,-1]
    def cut(t,y):
        return y[1]+np.log(p['N'])
    cut.direction=-1
    def peak(t,y):
        return y[0]-p['sc']
    peak.direction=-1
    tail=integrate(lambda t,y:rhs(p,y,p['c0'],p['q0']),(t2,t2+max(120.,t2-t1)),endpoint,
                   events=(cut,peak),max_step=.5)
    assert len(tail.t_events[0])==1 and tail.y[[0,2],-1].sum()<p['sc']
    logs=tail.y_events[1][:,1] if len(tail.y_events[1]) else []
    assert max(np.r_[endpoint[1],logs,tail.y[1,-1]])-np.log(p['theta'])<1e-9
    cut_y=tail.y_events[0][0]
    return dict(duration=t2-t1,J2=endpoint[6],Icum_cut=p['S0']+p['Sq0']-p['N']*(cut_y[0]+cut_y[2]))


def read(name):
    return json.loads((OUT/name).read_text(encoding='utf-8'))


def run():
    archive=json.loads((AUDIT/'results/new4w/return14_summary.json').read_text(encoding='utf-8'))['cases']
    numbers=(AUDIT.parent/'paper/generated/nr_numbers.tex').read_text(encoding='utf-8')
    printed=dict(re.findall(r'\\newcommand\{\\(nrRw\w+)\}\{([\d.]+)\}',numbers))
    table=[]
    extras={}
    for case in ['base','xian']:
        p=parameters(case,'return14')
        src=archive[case]
        ocl={}
        for target in ['quadratic','time']:
            a=read(f'{case}_return14_{target}_n320_seed1.json')
            assert a['success']
            ocl[target]=replay(f'{case}_s5_{target}',a,p)
            lam=np.array(a['lam'])
            idx=np.flatnonzero(lam<.99)
            ocl[target]['first_fraction_below_0p99']=float(idx[0]/len(lam)) if len(idx) else None
            if target=='quadratic':
                mid=(np.arange(len(lam))+.5)/len(lam)
                i=idx[0]
                cross=mid[i-1]+(.99-lam[i-1])*(mid[i]-mid[i-1])/(lam[i]-lam[i-1])
                nominal=np.linspace(0,1,161)
                ocl[target]['front_fraction_midpoint_interpolation']=float(cross)
                ocl[target]['first_below_at_161_nodes']=float(nominal[np.flatnonzero(np.interp(nominal,mid,lam)<.99)[0]])
        sh=read(f'{case}_return14_shoot_best.json')
        assert sh['solver_success']
        shooting=replay(f'{case}_s5_shoot80',sh,p)
        a80=read(f'{case}_return14_quadratic_n80_seed1.json')
        same80=replay(f'{case}_s5_openocl80',a80,p)
        for law,code in [('q_only','Q'),('quadratic','O'),('opt_noreturn','M'),('c_only','C')]:
            res=ocl['quadratic'] if law=='quadratic' else fixed(p,case,law)
            original=src['optimization']['cost']['final_replay'] if law=='quadratic' else src['references'][law]
            for new,old,suffix in [('duration','duration','Dt'),('J2','J','J'),('Icum_cut','C_Tcut','Inf')]:
                macro='nrRw'+('Base' if case=='base' else 'Xian')+code+suffix
                original_display=printed[macro]
                places=len(original_display.split('.')[1]) if '.' in original_display else 0
                factor=1e6 if case=='xian' and suffix=='Inf' else 1
                recomputed=f'{res[new]/factor:.{places}f}'
                table.append(dict(case=case,strategy=law,metric=new,new_value=res[new],
                    archived_value=original[old],difference=res[new]-original[old],
                    manuscript_display=original_display,new_display=recomputed,match=recomputed==original_display))
        extras[case]=dict(cost=ocl['quadratic'],time=ocl['time'],shooting80=shooting,openocl80=same80,
                          paper_cost=src['optimization']['cost']['final_replay']['J'],
                          paper_time=src['optimization']['time']['final_replay']['duration'])
        print(case,'cost',ocl['quadratic']['J2'],'duration',ocl['quadratic']['duration'],
              'minimum time',ocl['time']['duration'],'80-segment cost difference',same80['J2']-shooting['J2'],flush=True)
    with (OUT/'s5_table.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=table[0]); w.writeheader(); w.writerows(table)
    (OUT/'s5_checks.json').write_text(json.dumps(extras,indent=2),encoding='utf-8')
    print('table matches:',sum(r['match'] for r in table),'/',len(table))
    for r in table:
        if not r['match']: print(r)


if __name__=='__main__':
    run()
