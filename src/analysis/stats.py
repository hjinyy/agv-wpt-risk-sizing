from __future__ import annotations
import numpy as np
from scipy.stats import t as student_t, ttest_rel

def paired_comparison(a: np.ndarray,b: np.ndarray,alpha: float=0.05)->dict:
    """Paired a-b summary with a two-sided Student-t confidence interval."""
    x=np.asarray(a,dtype=float); y=np.asarray(b,dtype=float)
    if x.ndim!=1 or y.ndim!=1 or x.shape!=y.shape or x.size==0:
        raise ValueError("a and b must be nonempty 1-D arrays of equal length")
    if not 0.0<alpha<1.0: raise ValueError("alpha must be in (0,1)")
    if not np.all(np.isfinite(x)) or not np.all(np.isfinite(y)):
        raise ValueError("paired inputs must be finite")
    d=x-y; n=d.size; mean=float(d.mean()); sd=float(d.std(ddof=1)) if n>1 else 0.0
    if n<2 or sd==0.0:
        low=high=mean
        p=1.0
    else:
        se=sd/np.sqrt(n); critical=float(student_t.ppf(1-alpha/2,n-1))
        low=mean-critical*se; high=mean+critical*se
        p=float(ttest_rel(x,y).pvalue)
    return {"n":int(n),"mean_diff":mean,"sd_diff":sd,"ci_low":float(low),"ci_high":float(high),"p_value":p}

def benjamini_hochberg(p_values:list[float])->list[float]:
    """Return BH FDR-adjusted p-values in the original order."""
    p=np.asarray(p_values,dtype=float)
    if p.ndim!=1 or np.any(~np.isfinite(p)) or np.any((p<0)|(p>1)):
        raise ValueError("p_values must be a 1-D sequence in [0,1]")
    m=len(p)
    if not m:return []
    order=np.argsort(p,kind="mergesort"); ranked=p[order]
    adjusted=np.minimum.accumulate((ranked*m/np.arange(1,m+1))[::-1])[::-1]
    out=np.empty(m,dtype=float); out[order]=np.clip(adjusted,0.,1.)
    return out.tolist()
