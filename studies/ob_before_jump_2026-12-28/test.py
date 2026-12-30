"""Order block before the jump. Rules in SPEC.md. Run: python3 test.py > results.txt"""
import sys
from pathlib import Path
import numpy as np, pandas as pd
R = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(R / "catalog_100_2026-11-08"))
from common import O, H, L, C, N, t, sid, sfirst, send, smin, YEAR, ATR, E50
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import roc_auc_score
COST, STOP, TGT, HOLD = 0.35, 1.0, 2.0, 24
Z = np.load(R / "tokyo_obfvg_2026-11-08" / "zones.npz")
m = (Z["kind"] < 2) & (Z["touch"] > 600)
z = pd.DataFrame({k: Z[k][m] for k in ("kind", "side", "top", "bot", "created", "touch")})
z["px"] = np.where(z.side == 1, z.top, z.bot)
z = z.sort_values(["touch", "side", "kind", "created"], ascending=[True, True, False, False]).drop_duplicates(["touch", "side"]).reset_index(drop=True)

def trade(j, d, px):
    """limit fill at px in bar j; returns gross R, jumped?"""
    A = ATR[j - 1]; s, g = px - d * STOP * A, px + d * TGT * A
    if (L[j] <= s) if d == 1 else (H[j] >= s): return -STOP, 0
    end = min(j + HOLD, send[j])
    for q in range(j + 1, end + 1):
        if d * (O[q] - s) <= 0: return d * (O[q] - px) / A, 0
        if (L[q] <= s) if d == 1 else (H[q] >= s): return -STOP, 0
        if (H[q] >= g) if d == 1 else (L[q] <= g): return TGT, 1
    return d * (C[end] - px) / A, 0

def add(T):
    r = np.array([trade(j, d, p) for j, d, p in zip(T.touch, T.side, T.px)])
    T["gross"], T["jump"] = r[:, 0], r[:, 1].astype(int)
    T["net"] = T.gross - COST / ATR[T.touch.to_numpy() - 1]; T["year"] = YEAR[T.touch]; T["day"] = sid[T.touch]
    return T
z = add(z)
# RANDOM: same year, 30-min slot, direction and order depth, a bar where that order would really fill
rng = np.random.default_rng(7); slot = smin // 30
pool = {k: v.to_numpy() for k, v in pd.Series(np.arange(601, N)).groupby([YEAR[601:], slot[601:]])}
rows = []
for j, d, p in zip(z.touch, z.side, z.px):
    depth = d * (O[j] - p) / ATR[j - 1]; c = pool[(YEAR[j], slot[j])]
    for _ in range(400):
        q = rng.choice(c); px = O[q] - d * depth * ATR[q - 1]
        if (L[q] <= px) if d == 1 else (H[q] >= px): rows.append((q, d, px)); break
ctl = add(pd.DataFrame(rows, columns=["touch", "side", "px"]))
# facts known at the close of bar touch-1
x = (H + L + C) / 3
vw = pd.Series(x).groupby(sid).cumsum().to_numpy() / (pd.Series(x).groupby(sid).cumcount().to_numpy() + 1)
sh = pd.Series(H).groupby(sid).cummax().to_numpy(); sl = pd.Series(L).groupby(sid).cummin().to_numpy()
atr_slow = pd.Series(ATR).rolling(576, min_periods=200).mean().to_numpy()
j = z.touch.to_numpy(); p = j - 1; d = z.side.to_numpy(); A = ATR[p]; cr = z.created.to_numpy()
F = pd.DataFrame({"kind": z.kind, "side": d, "height": (z.top - z.bot) / A, "age": np.log1p(j - cr), "slot": smin[j],
    "vol": A / atr_slow[p], "dist": d * (C[p] - z.px) / A, "vwap": d * (C[p] - vw[p]) / A, "ema50": d * (C[p] - E50[p]) / A,
    "rng_pos": np.where(d == 1, C[p] - sl[p], sh[p] - C[p]) / A, "last_body": d * (C[p] - O[p]) / A, "last_range": (H[p] - L[p]) / A})
for k in (3, 12, 48, 288): F[f"mom{k}"] = d * (C[p] - C[p - k]) / A
tr, va, te = z.year <= 2019, z.year.between(2020, 2022), z.year >= 2023
M = lambda: HistGradientBoostingClassifier(max_depth=3, learning_rate=0.05, max_iter=200, min_samples_leaf=200, random_state=0)
z["score"] = M().fit(F[tr], z.jump[tr]).predict_proba(F)[:, 1]
cut = z.score[va].quantile(0.8)

def line(name, T):
    g = T.groupby("day").net.agg(["sum", "count"]); mu = T.net.mean()
    se = np.sqrt(((g["sum"] - mu * g["count"]) ** 2).sum()) / len(T)
    print(f"{name:36s} n {len(T):6,d}  jumps {100*T.jump.mean():5.1f}%  before cost {T.gross.mean():+.3f}R  after cost {mu:+.3f}R  t {mu/se:+.1f}")
if __name__ == "__main__":
    for nm, q in (("ALL 2012-2026", lambda T: T.year > 0), ("2012-2019", lambda T: T.year <= 2019), ("2020-2022", lambda T: T.year.between(2020, 2022)), ("2023-2026 (judged)", lambda T: T.year >= 2023)):
        print("\n" + nm); a, b = z[q(z)], ctl[q(ctl)]
        line("1 CHEAT (only those that jumped)", a[a.jump == 1]); line("2 HONEST (every order block)", a); line("3 RANDOM (no order block)", b)
        line("4 FILTER (model picks)", a[a.score >= cut])
    print(f"\nModel ranking skill (0.50 = coin flip): train {roc_auc_score(z.jump[tr], z.score[tr]):.3f}  2020-22 {roc_auc_score(z.jump[va], z.score[va]):.3f}  2023-26 {roc_auc_score(z.jump[te], z.score[te]):.3f}")
    # checks
    leak = F.assign(future=z.jump); s = M().fit(leak[tr], z.jump[tr]).predict_proba(leak[te])[:, 1]
    print(f"Check: add the future to the model -> {roc_auc_score(z.jump[te], s):.3f} (must be 1.0, proves the pipeline can find real information)")
    y = z.jump[tr].sample(frac=1, random_state=1).to_numpy(); s = M().fit(F[tr], y).predict_proba(F[te])[:, 1]
    print(f"Check: shuffled answers -> {roc_auc_score(z.jump[te], s):.3f} (must be near 0.50)")
    print("Filter by year, after cost R:", z[(z.score >= cut)].groupby("year").net.mean().round(3).to_dict())
    w = z[te & (z.score >= cut)]; print("Judged period, HONEST by block type:", z[te].groupby("kind")[["gross", "net"]].mean().round(3).to_dict("index"), "| buys/sells before cost:", z[te].groupby("side").gross.mean().round(3).to_dict())
    print("ATR median points in judged period:", round(float(np.median(ATR[z.touch[te] - 1])), 2), "| data:", pd.to_datetime(t[0], unit="s").date(), "to", pd.to_datetime(t[-1], unit="s").date())
