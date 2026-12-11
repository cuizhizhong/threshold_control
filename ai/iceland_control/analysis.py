"""Conditional inversion of Icelandic case flows and threshold-policy comparisons.
Run: python analysis.py   (Python 3, numpy, pandas, scipy).
Results are written to the adjacent results directory.
"""
from pathlib import Path
import json

import numpy as np
import pandas as pd
from scipy.linalg import solveh_banded
from scipy.special import xlogy
from scipy.integrate import solve_ivp
from numpy.polynomial.legendre import leggauss
from ice_threshold import simulate_threshold

HOME_DIR = Path(__file__).resolve().parent
OUT = HOME_DIR / "results"
OUT.mkdir(exist_ok=True)
N = 368010
data = pd.read_csv(HOME_DIR / "observations.csv")
obs = data[["domestic_outside_quarantine_at_diagnosis", "domestic_in_quarantine_at_diagnosis"]].to_numpy(float)
dates = data.date.to_numpy()
adjacent = pd.read_csv(HOME_DIR / "adjacent_reports.csv").set_index("date")
all_reports = pd.concat([adjacent, pd.DataFrame(obs, index=dates, columns=adjacent.columns)]).sort_index()
pre = adjacent.loc[adjacent.index < dates[0], "community_count"].to_numpy()
nodes, weights = leggauss(32)
sday, wday = (nodes + 1) / 2, weights / 2
h = len(data)
assert h == 91 and obs.sum() == 2997

def smooth(y, lam, keep=None):
    """Poisson log intensity with a second-difference penalty and free endpoints."""
    m = len(y)
    keep = np.ones(m) if keep is None else np.asarray(keep, dtype=float)
    diff = np.diff(np.eye(m), n=2, axis=0)
    penalty = lam * (diff.T @ diff)
    z = np.full(m, np.log((keep @ y)/keep.sum()))
    for _ in range(120):
        mean = np.exp(z)
        g = keep*(mean-y) + penalty @ z
        diag = keep*mean + np.diag(penalty)
        band = np.zeros((3,m))
        band[0] = diag
        band[1,:-1] = np.diag(penalty, k=1)
        band[2,:-2] = np.diag(penalty, k=2)
        step = solveh_banded(band, g, lower=True, check_finite=False)
        if np.max(np.abs(step)) < 1e-9: break
        scale = min(1.,2/max(1.e-30,np.max(np.abs(step))))
        z -= scale*step
    else:
        raise RuntimeError("Smoother failed to converge")
    return np.exp(z)

def deviance(y,m):
    return 2*(xlogy(y,y/m)-(y-m))

def choose_lam(y):
    grid = 10.**np.arange(-1.5,3.01,.25)
    cv=[]
    for lam in grid:
        loss=0.
        for i in range(7):
            test=np.arange(len(y))%7==i
            fit=smooth(y,lam,~test)
            loss+=deviance(y[test],fit[test]).sum()
        cv.append(loss)
    return grid[np.argmin(cv)],cv,grid

lams=[]
cvs=[]
for i,label in enumerate(["community","quarantine"]):
    lam,cv,grid=choose_lam(obs[:,i]);lams.append(float(lam))
    cvs.extend(dict(channel=label,penalty=k,cv_poisson_deviance=v) for k,v in zip(grid,cv))
pd.DataFrame(cvs).to_csv(OUT/"smoothing_cv.csv",index=False)
smoothed=np.column_stack([smooth(obs[:,i],lams[i]) for i in range(2)])
assert np.max(np.abs(smoothed.sum(axis=0)-obs.sum(axis=0))) < 2e-6

def warm_I(g, rho, past):
    i=0.
    for x in past/rho:
        i=i*np.exp(-g)+x*(-np.expm1(-g))/g
    return i

def reconstruct(daily, beta, g, I0, S0):
    """Daily flows are piecewise constant; S and I are integrated analytically."""
    u,z=daily.T
    f=u+z; q=z/f
    loss=u+z/beta
    Se=np.r_[S0,S0-np.cumsum(loss)]
    Ie=[I0]
    for x in u:
        Ie.append(Ie[-1]*np.exp(-g)+x*(-np.expm1(-g))/g)
    Ie=np.array(Ie)
    iq=Ie[:-1,None]*np.exp(-g*sday)+u[:,None]*(-np.expm1(-g*sday))/g
    sq=Se[:-1,None]-loss[:,None]*sday
    if sq.min()<=0 or iq.min()<=0: raise ValueError("nonpositive compartment")
    cq=N*f[:,None]/(beta*sq*iq)
    i_mid=Ie[:-1]*np.exp(-g*.5)+u*(-np.expm1(-g*.5))/g
    return dict(u=u,z=z,f=f,q=q,Se=Se,Ie=Ie,cq=cq,c=cq@wday,I_mid=i_mid,
                re=u/(g*i_mid),exposure=(sq*iq)@wday,loss=loss)

def raw_reference(y,beta,g,I0,S0):
    # Raw daily case labels may have zero total; pooled exposure still exists.
    u,z=y.T
    loss=u+z/beta
    i=I0; S=S0; exposure=0.
    for x,ls in zip(u,loss):
        expo=(S-ls*sday)*(i*np.exp(-g*sday)+x*(-np.expm1(-g*sday))/g)
        exposure += expo@wday
        i=i*np.exp(-g)+x*(-np.expm1(-g))/g
        S-=ls
    return N*(u+z).sum()/(beta*exposure),z.sum()/(u+z).sum()

def J_history(hist,c0,q0):
    uc=np.maximum(1.-hist["cq"]/c0,0.)
    uq=np.maximum((hist["q"]-q0)/(1-q0),0.)
    return (uc**2)@wday+2*uq**2

def scenario(name,beta=.07,dur=5.,rho_u=1.,rho_z=1.,sfrac=.99,eta_frac=.001,
             reference="pre14",smooth_factor=1.,details=False,make_curve=False, lag=(0,0)):
    g=1/dur
    # For sensitivity, fixed times from infection to diagnosis shift the two
    # reporting series back separately. Use actual records through Dec 5.
    source=obs
    past=pre
    if lag!=(0,0):
        shifted=lambda d,k: (pd.to_datetime(d)+pd.to_timedelta(k,unit="D")).strftime("%Y-%m-%d")
        source=np.column_stack([all_reports.loc[shifted(dates,k),col].to_numpy() for k,col in zip(lag,adjacent.columns)])
        warmdates=adjacent.index[adjacent.index<dates[0]]
        past=all_reports.loc[shifted(warmdates,lag[0]),"community_count"].to_numpy()
    observations=source/np.array([rho_u,rho_z])
    base_fit=smoothed if smooth_factor==1. and lag==(0,0) else np.column_stack([
        smooth(source[:,i],lams[i]*smooth_factor) for i in range(2)])
    fit=base_fit/np.array([rho_u,rho_z])
    S0=N*sfrac
    I0=warm_I(g,rho_u,past)
    hist=reconstruct(fit,beta,g,I0,S0)
    start=0
    if reference=="day1":
        q0=hist["q"][0]; c0=N*hist["f"][0]/(beta*S0*I0)
    elif reference in ("wave3","wave7","wave10","wave14"):
        start=14
        ref_days=int(reference[4:])
        S0,I0=hist["Se"][start],hist["Ie"][start]
        c0,q0=raw_reference(observations[start:start+ref_days],beta,g,I0,S0)
    elif reference in ("pre14","pre7"):
        n=14 if reference=="pre14" else 7
        c0,q0=raw_reference(observations[:n],beta,g,I0,S0)
    else: raise ValueError(reference)
    eta=eta_frac*N
    end=h-start
    j=J_history(hist,c0,q0)[start:]
    ce=np.r_[0,np.cumsum(hist["f"][start:])]
    je=np.r_[0,np.cumsum(j)]
    common=dict(scenario=name,start=dates[start],days=end,beta=beta,community_days=dur,
                rho_community=rho_u,rho_quarantine=rho_z,susceptible_fraction_sep1=sfrac,
                eta=eta,reference=reference,smoothing_factor=smooth_factor,lag_community=lag[0],lag_quarantine=lag[1],
                c0=c0,q0=q0,I0=I0,S0=S0,Re_routine_initial=beta*c0*(1-q0)*S0/(g*N))
    rows=[dict(**common,strategy="historical",cases_window=ce[-1],J_window=je[-1],
               peak_I_window=hist["Ie"][start:].max(),I_at_window_end=hist["Ie"][-1])]
    curves=[]
    if details or make_curve:
        curves.extend(dict(t=i,strategy="historical",cumulative=ce[i],J=je[i],I=hist["Ie"][start+i]) for i in range(end+1))
    for policy in ["routine","contact_only","q_only","optimal"]:
        res=simulate_threshold(N,beta,g,c0,q0,S0,I0,eta,policy,end,
                               sample_times=range(end+1) if (details or make_curve) else None)
        rows.append(dict(**common,strategy=policy,cases_window=res["cum_horizon"],
                         J_window=res["J_horizon"],peak_I_window=res["peak_horizon"],
                         I_at_window_end=res["I_horizon"],t1=res["t1"],t2=res["t2"],
                         t_descending_I1=res["t_end"],J_full=res["J_end"],cases_full=res["cum_end"],
                         cases_at_exit=res["cum_exit"],routine_uncontrolled_peak=res["baseline_peak"]))
        if details or make_curve:
            curves.extend(dict(t=x['t'],strategy=policy,cumulative=x['cum'],J=x['J'],I=x['I']) for x in res['trajectory'])
    if make_curve:
        pd.DataFrame(curves).to_csv(OUT/(name+"_curves.csv"),index=False)
    if details:
        table=pd.DataFrame(dict(date=dates,community_observed=obs[:,0].astype(int),quarantine_observed=obs[:,1].astype(int),
            community_fit=fit[:,0],quarantine_fit=fit[:,1],c_effective=hist['c'],q_effective=hist['q'],
            Re_effective=hist['re'],I_mid=hist['I_mid'],S_start=hist['Se'][:-1],I_start=hist['Ie'][:-1],
            I_end=hist['Ie'][1:],c0=c0,q0=q0,J_day=j))
        table.to_csv(OUT/"daily.csv",index=False)
        pd.DataFrame(curves).to_csv(OUT/"curves.csv",index=False)
        # Independent forward integration of recovered time-dependent controls.
        # The prescribed c(t) is evaluated from the reconstruction, separate from
        # the solver states. Forward equations therefore test the inversion.
        state=np.array([S0,I0,0.,0.])
        maxerr=0.
        for i in range(h):
            u,z=fit[i]; q=z/(u+z); dx=u+z/beta
            def rhs(t,y):
                si=hist["Se"][i]-t*dx
                ii=hist["Ie"][i]*np.exp(-g*t)+u*(-np.expm1(-g*t))/g
                c=N*(u+z)/(beta*si*ii)
                a=c*y[0]*y[1]/N
                return [-a*(beta+(1-beta)*q),a*beta*(1-q)-g*y[1],a*beta*(1-q),a*beta*q]
            old=state.copy()
            ode=solve_ivp(rhs,[0,1],state,rtol=2e-11,atol=1e-11,method="DOP853")
            assert ode.success
            state=ode.y[:,-1]
            maxerr=max(maxerr,*abs((state-old)[2:]-fit[i]))
        checks=dict(max_daily_forward_count_error=maxerr,
                    fitted_channel_sum=fit.sum(axis=0).tolist(),observed_channel_sum=obs.sum(axis=0).tolist(),
                    within_sample_MAE=np.mean(abs(fit-obs),axis=0).tolist(),
                    within_sample_RMSE=np.sqrt(np.mean((fit-obs)**2,axis=0)).tolist(),
                    chosen_penalties=lams,history_Re_end=hist['re'][-1],
                    c_min=hist['c'].min(),c_max=hist['c'].max(),q_min=hist['q'].min(),q_max=hist['q'].max())
        assert maxerr<1e-4
        (OUT/"checks.json").write_text(json.dumps(checks,indent=2))
    return rows

main=scenario("main",details=True)
alternative=[("beta_005",{"beta":.05}),("beta_015",{"beta":.15}),("beta_0266",{"beta":.266}),
             ("duration_3",{"dur":3.}),("duration_7",{"dur":7.}),
             ("rho_both_087",{"rho_u":.87,"rho_z":.87}),("rho_diff",{"rho_u":.75,"rho_z":.95}),
             ("S0_098",{"sfrac":.98}),("S0_0995",{"sfrac":.995}),
             ("eta_half",{"eta_frac":.0005}),("eta_double",{"eta_frac":.002}),
             ("first_day",{"reference":"day1"}),("first_week",{"reference":"pre7"}),
             ("wave_start",{"reference":"wave7","make_curve":True}),("delay_U5_Q3",{"lag":(5,3)}),("rougher",{"smooth_factor":.25}),("smoother",{"smooth_factor":4.})]
wave_alternatives=[
    ("wave_ref3",{"reference":"wave3"}),("wave_ref10",{"reference":"wave10"}),
    ("wave_ref14",{"reference":"wave14"}),("wave_beta_005",{"beta":.05}),
    ("wave_beta_015",{"beta":.15}),("wave_duration_3",{"dur":3.}),
    ("wave_duration_7",{"dur":7.}),("wave_eta_half",{"eta_frac":.0005}),
    ("wave_eta_double",{"eta_frac":.002}),("wave_rho_both_087",{"rho_u":.87,"rho_z":.87}),
    ("wave_delay_U5_Q3",{"lag":(5,3)}),("wave_smoother",{"smooth_factor":4.}),
    ("wave_rougher",{"smooth_factor":.25})]
alternative.extend((name, {"reference":"wave7",**kwargs}) for name,kwargs in wave_alternatives)
results=main+[r for name,kwargs in alternative for r in scenario(name,**kwargs)]
pd.DataFrame(results).to_csv(OUT/"scenarios.csv",index=False)
print(pd.DataFrame(main)[['strategy','cases_window','J_window','peak_I_window','t1','t2','J_full','cases_full']].to_string(index=False))
