"""Checks made AFTER seeing the result (descriptive only)."""
from test import *
busy = ["vol", "slot"]
s = M().fit(F[tr][busy], z.jump[tr]).predict_proba(F[te][busy])[:, 1]
print("Skill 2023-26 with only busy-ness facts (volatility, time):", round(roc_auc_score(z.jump[te], s), 3))
rest = [c for c in F if c not in busy]
s = M().fit(F[tr][rest], z.jump[tr]).predict_proba(F[te][rest])[:, 1]
print("Skill 2023-26 with everything else:", round(roc_auc_score(z.jump[te], s), 3))
days = z.day[te].unique(); g = {k: v for k, v in z[te].groupby("day").indices.items()}; T = z[te]; y, sc = T.jump.to_numpy(), T.score.to_numpy(); r = np.random.default_rng(1); b = []
for _ in range(500):
    i = np.concatenate([g[k] for k in r.choice(days, len(days))]); b.append(roc_auc_score(y[i], sc[i]))
print("Model skill 95% range (whole days resampled):", np.round(np.percentile(b, [2.5, 97.5]), 3))
def tt(v, day):
    mu = v.mean(); q = (v - mu).groupby(day).sum(); return mu, mu / (np.sqrt((q**2).sum()) / len(v))
for nm, w in (("FILTER 2023-26", z[te & (z.score >= cut)]), ("HONEST 2023-26", z[te]), ("FILTER 2025-26", z[(z.year >= 2025) & (z.score >= cut)])):
    print(nm, "n", len(w), "before cost %+.3fR t %+.1f" % tt(w.gross, w.day), "| after %+.3fR t %+.1f" % tt(w.net, w.day))
# independent re-count of outcomes with a plain vectorised rule on 300 random touches
k = z.sample(300, random_state=3); bad = 0
for a, d, p, jp in zip(k.touch, k.side, k.px, k.jump):
    A = ATR[a-1]; e = min(a + 24, send[a]); hi, lo = H[a:e+1], L[a:e+1]
    st = (lo <= p - A) if d == 1 else (hi >= p + A); tg = (hi >= p + 2*A) if d == 1 else (lo <= p - 2*A); tg[0] = False
    fs = np.argmax(st) if st.any() else 999; ft = np.argmax(tg) if tg.any() else 999
    bad += int(ft < fs) != jp
print("Re-count mismatches out of 300:", bad)
