exec(open("lib.py").read())
x0=int(np.searchsorted(ns,pd.Timestamp("2021-02-18 13:10").value))
print("ATR",atr[x0]); print("lows before:",[(ny[s3[p]].strftime("%d %H:%M"),round(L3[p],1)) for p in PL if x0-900<s3[p]<x0+240])
print("highs after:",[(ny[s3[p]].strftime("%d %H:%M"),round(H3[p],1)) for p in PH if x0<s3[p]<x0+700])
