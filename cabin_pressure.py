"""
Cabin Pressure: Airline Passenger Satisfaction & Key Driver Study
-----------------------------------------------------------------
Input : airline_passenger_satisfaction.csv  (Kaggle, "Airline Passenger Satisfaction", 129,880 rows)
Run   : pip install pandas numpy scipy scikit-learn openpyxl
        python cabin_pressure.py
Output: outputs/ folder (clean data, banner table, driver analysis, Excel workbook)
        results.txt  (every headline number used in the deck, resume and README)
"""
import numpy as np, pandas as pd
from pathlib import Path
from scipy.stats import chi2_contingency, norm
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
from sklearn.metrics import roc_auc_score

OUT = Path("outputs"); OUT.mkdir(exist_ok=True)
log = []
def say(s=""):
    print(s); log.append(s)

raw = pd.read_csv("airline_passenger_satisfaction.csv")
ATT = ['Departure and Arrival Time Convenience','Ease of Online Booking','Check-in Service','Online Boarding',
       'Gate Location','On-board Service','Seat Comfort','Leg Room Service','Cleanliness','Food and Drink',
       'In-flight Service','In-flight Wifi Service','In-flight Entertainment','Baggage Handling']

# ================= 1. DATA QC =================
say("=== 1. DATA QUALITY CONTROL ===")
say(f"Responses received: {len(raw):,} | columns: {raw.shape[1]} | rating attributes: {len(ATT)}")
qc = pd.DataFrame(index=raw.index)
qc["duplicate_id"]   = raw.ID.duplicated()
qc["under_18"]       = raw.Age < 18
qc["out_of_range"]   = ~raw[ATT].isin([0,1,2,3,4,5]).all(axis=1)
qc["straight_liner"] = raw[ATT].replace(0, np.nan).nunique(axis=1) == 1
for c, v in qc.sum().items():
    say(f"  {c:<15} {v:>7,}")
say(f"  missing Arrival Delay: {raw['Arrival Delay'].isna().sum():,} (kept; excluded only from delay analysis)")
zero = (raw[ATT] == 0)
say(f"  '0' ratings (= not applicable): {int(zero.values.sum()):,} cells in {int(zero.any(axis=1).sum()):,} responses "
    f"-> treated as missing, NOT as a low score")
remove = qc.duplicate_id | qc.under_18 | qc.out_of_range | qc.straight_liner
df = raw[~remove].copy()
df[ATT] = df[ATT].replace(0, np.nan)
df["satisfied"] = (df.Satisfaction == "Satisfied").astype(int)
say(f"Removed: {int(remove.sum()):,} ({remove.mean():.1%}) | clean base: {len(df):,}")
all_sat = (raw.Satisfaction == "Satisfied")
say(f"  Sensitivity: satisfied among ALL respondents {all_sat.mean():.1%} | under-18 only {all_sat[raw.Age < 18].mean():.1%} "
    f"-> excluding under-18s raises the headline; report the base as adult passengers (18+)")
qc.assign(removed=remove).sum().to_frame("count").to_csv(OUT/"qc_log.csv")
df.to_csv(OUT/"clean_responses.csv", index=False)

# ================= 2. HEADLINE + TOP-2-BOX =================
say(""); say("=== 2. HEADLINE SCORES ===")
say(f"Overall satisfied: {df.satisfied.mean():.1%} (n={len(df):,})")
t2b = pd.DataFrame({
    "top2box": (df[ATT] >= 4).sum() / df[ATT].notna().sum(),
    "mean":    df[ATT].mean(),
    "base":    df[ATT].notna().sum()}).sort_values("top2box")
t2b.round(4).to_csv(OUT/"top2box.csv")
say("Lowest 3 attributes by top-2-box (4 or 5 out of 5):")
for a, r in t2b.head(3).iterrows(): say(f"  {a}: {r.top2box:.1%}")
say("Highest 3:")
for a, r in t2b.tail(3)[::-1].iterrows(): say(f"  {a}: {r.top2box:.1%}")

# ================= 3. BANNER TABLE WITH SIG LETTERS =================
say(""); say("=== 3. BANNER TABLE: % SATISFIED WITH COLUMN SIGNIFICANCE (95%) ===")
def banner(col):
    g = df.groupby(col).satisfied.agg(["mean","size"])
    letters = {k: chr(65+i) for i, k in enumerate(g.index)}
    sig = {}
    for a in g.index:
        higher = []
        for b in g.index:
            if a == b: continue
            p1, n1, p2, n2 = g.loc[a,"mean"], g.loc[a,"size"], g.loc[b,"mean"], g.loc[b,"size"]
            p = (p1*n1 + p2*n2)/(n1+n2); se = np.sqrt(p*(1-p)*(1/n1+1/n2))
            if (p1-p2)/se > norm.ppf(0.975): higher.append(letters[b])
        sig[a] = "".join(higher)
    chi2, pval, *_ = chi2_contingency(pd.crosstab(df[col], df.satisfied))
    return pd.DataFrame({"letter": pd.Series(letters), "base": g["size"], "pct_satisfied": g["mean"].round(4),
                         "higher_than": pd.Series(sig)}), pval
banners = {}
for col in ["Class","Type of Travel","Customer Type","Gender"]:
    t, pval = banner(col); banners[col] = t
    say(f"{col} (chi-square p={pval:.3g}):")
    for k, r in t.iterrows():
        say(f"  [{r.letter}] {k:<24} n={r.base:>7,}  satisfied {r.pct_satisfied:.1%}  higher than: {r.higher_than or '-'}")

# ================= 4. KEY DRIVER ANALYSIS =================
say(""); say("=== 4. KEY DRIVER ANALYSIS ===")
X = df[ATT].fillna(df[ATT].median())
y = df.satisfied
Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.3, stratify=y, random_state=42)
sc = StandardScaler().fit(Xtr)
lr = LogisticRegression(max_iter=2000).fit(sc.transform(Xtr), ytr)
auc = roc_auc_score(yte, lr.predict_proba(sc.transform(Xte))[:,1])
coef = pd.Series(lr.coef_[0], index=ATT)
corr = X.apply(lambda c: np.corrcoef(c, y)[0,1])
drivers = pd.DataFrame({
    "std_coef": coef.round(3),
    "relative_importance": (coef.clip(lower=0) / coef.clip(lower=0).sum()).round(4),
    "correlation": corr.round(3),
    "top2box": t2b.top2box.round(4)}).sort_values("relative_importance", ascending=False)
say(f"Model: logistic regression on the 14 ratings, test AUC {auc:.3f} (ratings alone explain satisfaction well)")
say("Top 5 drivers by relative importance:")
for a, r in drivers.head(5).iterrows():
    say(f"  {a}: {r.relative_importance:.1%} of importance | top-2-box {r.top2box:.1%}")
neg = drivers[drivers.std_coef < 0]
if len(neg): say("Attributes with a negative coefficient once others are controlled (overlap with other items): "
                 + ", ".join(neg.index))

# Importance-performance quadrant: importance = correlation, performance = top-2-box
# Note: the matrix uses simple correlation as importance; regression coefficients are less stable when ratings overlap.
imp_mid, perf_mid = drivers.correlation.median(), drivers.top2box.median()
def quad(r):
    hi_i, hi_p = r.correlation >= imp_mid, r.top2box >= perf_mid
    return {(True,False):"Fix first", (True,True):"Protect", (False,False):"Monitor", (False,True):"Maintain"}[(hi_i,hi_p)]
drivers["quadrant"] = drivers.apply(quad, axis=1)
drivers.to_csv(OUT/"key_drivers.csv")
say("Importance-performance quadrants (split at medians):")
for qd in ["Fix first","Protect","Maintain","Monitor"]:
    say(f"  {qd}: " + ", ".join(drivers.index[drivers.quadrant==qd]))

# ================= 5. SEGMENT GAP =================
say(""); say("=== 5. SEGMENT GAP: BUSINESS TRIP IN BUSINESS CLASS vs PERSONAL TRIP IN ECONOMY ===")
s1 = df[(df["Type of Travel"]=="Business") & (df.Class=="Business")]
s2 = df[(df["Type of Travel"]=="Personal") & (df.Class=="Economy")]
say(f"Segment A n={len(s1):,} satisfied {s1.satisfied.mean():.1%} | Segment B n={len(s2):,} satisfied {s2.satisfied.mean():.1%}")
tc = df.pivot_table(index="Type of Travel", columns="Class", values="satisfied", aggfunc="mean")
say("Travel type x class (% satisfied): " + "; ".join(f"{t} trip in {c} {tc.loc[t, c]:.1%}" for t in tc.index for c in tc.columns))
gap = ((s1[ATT]>=4).sum()/s1[ATT].notna().sum() - (s2[ATT]>=4).sum()/s2[ATT].notna().sum()).sort_values(ascending=False)
gap.round(4).to_csv(OUT/"segment_gap.csv", header=["t2b_gap_A_minus_B"])
say("Biggest top-2-box gaps (A minus B): " + ", ".join(f"{a} {v*100:+.1f} pts" for a, v in gap.head(3).items()))
say("Smallest gaps: " + ", ".join(f"{a} {v*100:+.1f} pts" for a, v in gap[gap.abs().sort_values().index].head(3).items()))
rev = gap[gap < 0]
if len(rev): say("Rated LOWER by segment A (reverse gap): " + ", ".join(f"{a} {v*100:+.1f} pts" for a, v in rev.items()))

# ================= 6. DELAYS =================
say(""); say("=== 6. ARRIVAL DELAY vs SATISFACTION ===")
dd = df.dropna(subset=["Arrival Delay"]).copy()
dd["delay_band"] = pd.cut(dd["Arrival Delay"], [-1,0,15,60,1e9], labels=["On time","1-15 min","16-60 min","60+ min"])
dl = dd.groupby("delay_band", observed=True).satisfied.agg(["size","mean"])
dl.round(4).to_csv(OUT/"delay_bands.csv")
for k, r in dl.iterrows(): say(f"  {k:<10} n={int(r['size']):>7,}  satisfied {r['mean']:.1%}")

# ================= 7. EXCEL WORKBOOK =================
with pd.ExcelWriter(OUT/"cabin_pressure_tables.xlsx") as xw:
    qc.assign(removed=remove).sum().to_frame("count").to_excel(xw, sheet_name="QC_Log")
    t2b.round(4).to_excel(xw, sheet_name="Top2Box")
    for col, t in banners.items(): t.to_excel(xw, sheet_name=("Banner_"+col)[:31].replace(" ","_"))
    drivers.to_excel(xw, sheet_name="Key_Drivers")
    gap.round(4).to_frame("t2b_gap").to_excel(xw, sheet_name="Segment_Gap")
    dl.round(4).to_excel(xw, sheet_name="Delays")
Path("results.txt").write_text("\n".join(log), encoding="utf-8")
print("\nSaved: results.txt and outputs/")
