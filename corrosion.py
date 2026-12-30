"""Rebar corrosion-initiation screening for Bangladesh RC elements.

Carbonation: x = K*sqrt(t)  ->  t = (cover/K)^2
Chloride (Fick's 2nd law, constant surface concentration, semi-infinite):
    C(x,t) = Cs * (1 - erf(x / (2*sqrt(D*t))))
solved for C = Ccrit by bisection. Screening/teaching only, not design.
"""
import math, random

SEC_PER_YEAR = 365.25*24*3600

def carbonation_years(cover_mm, k_mm_sqrt_yr):
    if cover_mm <= 0 or k_mm_sqrt_yr <= 0: raise ValueError("cover and K must be positive")
    return (cover_mm/k_mm_sqrt_yr)**2

def chloride_at(cover_mm, years, cs_pct, d_m2_s):
    if years <= 0: return 0.0
    d_mm2_yr = d_m2_s*1e6*SEC_PER_YEAR
    return cs_pct*(1-math.erf(cover_mm/(2*math.sqrt(d_mm2_yr*years))))

def chloride_years(cover_mm, cs_pct, ccrit_pct, d_m2_s, cap=500.0):
    if min(cover_mm, cs_pct, ccrit_pct, d_m2_s) <= 0: raise ValueError("inputs must be positive")
    if cs_pct <= ccrit_pct: return math.inf
    lo, hi = 1e-9, cap
    if chloride_at(cover_mm, hi, cs_pct, d_m2_s) < ccrit_pct: return math.inf
    for _ in range(100):
        mid = (lo+hi)/2
        if chloride_at(cover_mm, mid, cs_pct, d_m2_s) < ccrit_pct: lo = mid
        else: hi = mid
    return (lo+hi)/2

def assess(cover_mm=40, k=4.0, cs=0.8, ccrit=0.4, d=5e-12, age=15, propagation=6):
    tc = carbonation_years(cover_mm, k)
    tl = chloride_years(cover_mm, cs, ccrit, d)
    ti = min(tc, tl)
    governing = "carbonation" if tc <= tl else "chloride"
    remaining = ti + propagation - age
    if remaining <= 0: risk = "Critical"
    elif remaining < 10: risk = "High"
    elif remaining < 25: risk = "Moderate"
    else: risk = "Low"
    return dict(carbonation_years=tc, chloride_years=tl, initiation_years=ti,
                governing=governing, remaining_years=remaining, risk=risk)

def monte_carlo(cover_mm=40, k=4.0, cs=0.8, ccrit=0.4, d=5e-12, age=15,
                propagation=6, n=4000, seed=42):
    rng = random.Random(seed); hits = 0; vals = []
    for _ in range(n):
        c = max(5.0, rng.gauss(cover_mm, 0.15*cover_mm))
        kk = k*math.exp(rng.gauss(0, 0.35))
        dd = d*math.exp(rng.gauss(0, 0.6))
        r = assess(c, kk, cs, ccrit, dd, age, propagation)
        vals.append(r["remaining_years"])
        if r["remaining_years"] <= 0: hits += 1
    vals.sort()
    return dict(p_expired=hits/n, median_remaining=vals[n//2],
                p10_remaining=vals[int(0.1*n)], p90_remaining=vals[int(0.9*n)])

def interventions(**kw):
    base = assess(**kw)["remaining_years"]
    opts = []
    variants = {
        "Extra 15 mm cover (new work / jacketing)": dict(kw, cover_mm=kw.get("cover_mm",40)+15),
        "Surface coating (K and D halved)": dict(kw, k=kw.get("k",4.0)/2, d=kw.get("d",5e-12)/2),
        "Denser concrete (D / 4)": dict(kw, d=kw.get("d",5e-12)/4),
        "Wash / reduce surface chloride 30%": dict(kw, cs=kw.get("cs",0.8)*0.7),
    }
    for name, v in variants.items():
        opts.append((name, assess(**v)["remaining_years"]-base))
    return sorted(opts, key=lambda x: -x[1])

if __name__ == "__main__":
    r = assess(); print({k: (round(v,2) if isinstance(v,float) else v) for k,v in r.items()})
    print(monte_carlo()); print(interventions())
