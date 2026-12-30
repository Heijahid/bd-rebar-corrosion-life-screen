# BD Rebar Corrosion Life Screen

**Live demo:** https://heijahid.github.io/bd-rebar-corrosion-life-screen/

How long before carbonation or chloride reaches the reinforcing steel in a
Bangladesh RC element — and which intervention buys the most years?

## Method

- **Carbonation front:** `x = K·√t`, so initiation at `t = (cover/K)²`.
- **Chloride ingress:** Fick's second law for a semi-infinite solid with
  constant surface concentration,
  `C(x,t) = Cs·(1 − erf(x / (2√(D·t))))`, solved by bisection for the year
  chloride at the steel reaches the critical content `Ccrit`.
- **Initiation** is whichever front arrives first. A user-supplied
  propagation allowance is added; remaining life subtracts element age.
- **Monte Carlo:** seeded, 4,000 runs varying cover (±15%), K and D
  (lognormal), reporting P(remaining life already used up).
- **Interventions ranked** by years gained: extra cover, coating,
  denser concrete (lower D), reduced surface chloride.

## Worked example (illustrative inputs)

Cover 40 mm, K = 4 mm/√yr, Cs = 0.8%, Ccrit = 0.4%, D = 5×10⁻¹² m²/s,
age 15 yr, propagation 6 yr:

- Carbonation reaches steel at **100.0 yr**; chloride at **11.1 yr** —
  chloride governs.
- Remaining life ≈ **2.1 yr (High risk)**; Monte Carlo P(used up) ≈ 38.6%.
- Denser concrete (D/4) buys ≈ +33.4 yr, the largest gain.

## Run

```bash
python3 corrosion.py
python3 -m unittest -v   # 14 tests
```

Open `index.html` for the browser demo (same equations).

## Limits — read before use

- Screening/teaching tool only. It does **not** replace inspection,
  cover-meter / half-cell / chloride-profile testing, or professional design.
- Constant Cs and D, no ageing factor, no cracks, no wetting–drying,
  no temperature or binding effects. Real D falls with age; cracked or
  honeycombed concrete short-circuits both fronts.
- Preset exposure values and the portfolio table are **illustrative /
  synthetic**, not code values or surveyed buildings. Enter measured
  cover and tested material values for any real element.
- Negative remaining life means "inspect now", not "failure is certain".

## Files

`corrosion.py` model · `test_corrosion.py` tests · `index.html` demo ·
`synthetic_elements.csv` labelled synthetic portfolio · `LICENSE` MIT
