"""Weekly chart spec for the week of 11/29 (letter dated 11/28). Run: python weekly_2026-11-29.py"""
import charts, pandas as pd
tz = "America/New_York"
ES, NQ = charts.load_1h("ES"), charts.load_1h("NQ")
ES5, NQ5 = charts.load("ES"), charts.load("NQ")
s = pd.Timestamp("2026-11-16 09:30", tz=tz); e = pd.Timestamp("2026-12-04 16:15", tz=tz)
w7 = ("wk 11/16", pd.Timestamp("2026-11-15 18:00", tz=tz), pd.Timestamp("2026-11-20 16:00", tz=tz))
w8 = ("wk 11/23", pd.Timestamp("2026-11-22 18:00", tz=tz), pd.Timestamp("2026-11-27 13:00", tz=tz))
w9 = ("wk 11/29", pd.Timestamp("2026-11-29 18:00", tz=tz), e)

es_lv = [
 {"p":[7593,7600],"label":"","kind":"up"},
 {"p":[7575],"label":"","kind":"ref"},
 {"p":[7558,7563],"label":"","kind":"up"},
 {"p":[7538.75],"label":"11/15 wk RTH high · 3-week balance top","kind":"ref"},
 {"p":[7490,7504],"label":"defensive on longs","kind":"up","strong":True},
 {"p":[7461,7469],"label":"LAAF monitor · Scenario 1 target","kind":"up","strong":True},
 {"p":[7412,7420],"label":"","kind":"up"},
 {"p":[7388,7396],"label":"","kind":"up","strong":True},
 {"p":[7346],"label":"July RTH low · Fri ETH high 7343","kind":"ref"},
 {"p":[7308,7322],"label":"Fri spike · week high 7320.5","kind":"pivot","strong":True},
 {"p":[7264,7269],"label":"daily · bulls favored above","kind":"ref"},
 {"p":[7214,7223],"label":"bull RTH gap · Fri low 7222.75","kind":"pivot","strong":True},
 {"p":[7140,7152],"label":"deepest seller trap","kind":"down","strong":True},
 {"p":[7079,7089],"label":"","kind":"down"},
 {"p":[6999,7003],"label":"","kind":"down","strong":True},
 {"p":[6982],"label":"Wed low 6982.5 · higher low","kind":"ref"},
 {"p":[6947,6955],"label":"","kind":"down"},
 {"p":[6898,6902],"label":"11/20 low 6898","kind":"down","strong":True}]
es_marks = [
 {"t":pd.Timestamp("2026-11-16 14:45",tz=tz),"y":7420.25,"label":"MON 11/16: lost 7490-7504 → 7420.25","dy":-110,"dx":-10},
 {"t":pd.Timestamp("2026-11-19 15:15",tz=tz),"y":7192.0,"label":"THU 11/19: box broke → trapdoor: 7192","dy":-150,"dx":-95},
 {"t":pd.Timestamp("2026-11-20 15:55",tz=tz),"y":6898.0,"label":"FRI 11/20: trend day down, spike low 6898","dy":-45,"dx":-95},
 {"t":pd.Timestamp("2026-11-23 10:30",tz=tz),"y":7313.25,"label":"MON: news cover rally → 7313.25, 7305-17 not cleared","dy":120,"dx":-80},
 {"t":pd.Timestamp("2026-11-25 09:45",tz=tz),"y":6982.5,"label":"WED: gap down → 6982.5 higher low → 7214","dy":-95,"dx":-60},
 {"t":pd.Timestamp("2026-11-27 12:55",tz=tz),"y":7320.5,"label":"FRI: gap held 7222.75 → spike 7320.5, new week high","dy":268,"dx":-95},
 {"t":pd.Timestamp("2026-11-30 15:50",tz=tz),"y":7383.75,"label":"MON 11/30: box 7314.5-7383.75, spike rejected at the 200d SMA","dy":150,"dx":-80},
 {"t":pd.Timestamp("2026-12-01 15:45",tz=tz),"y":7428.25,"label":"TUE 12/1: new distribution 7399-7428, low volume","dy":58,"dx":-75},
 {"t":pd.Timestamp("2026-12-02 09:55",tz=tz),"y":7438.25,"label":"WED 12/2: 3 fails at 7438 (poor high); 7388-96 held","dy":172,"dx":-95},
 {"t":pd.Timestamp("2026-12-03 07:55",tz=tz),"y":7315.5,"label":"THU 12/3: ON flush to 7315.5, back to 7432; daily balance","dy":-90,"dx":-95},
 {"t":pd.Timestamp("2026-12-04 15:25",tz=tz),"y":7278.25,"label":"FRI 12/4: NFP; 7388-96 sold, lost 7308-22 → 7278.25","dy":-170,"dx":-95}]
charts.weekly("ES", es_lv, ES, s, e, "charts/2026-W49_ES_weekly.png",
              "ES weekly  ·  11/16 – Fri 12/4  ·  week of 11/29 plan", profile_ranges=[w8, w9], marks=es_marks, d5prof=ES5)

nq_lv = [
 {"p":[28200,28233],"label":"failed-reclaim monitor","kind":"up","strong":True},
 {"p":[28096,28129],"label":"LAAF monitor · balance top area","kind":"up","strong":True},
 {"p":[27838],"label":"11/15 wk RTH high · YTD VWAP · pause","kind":"ref"},
 {"p":[27588,27622],"label":"LAAF monitor · B-singles fill here","kind":"up","strong":True},
 {"p":[27425,27458],"label":"","kind":"up","strong":True},
 {"p":[27313,27339],"label":"July RTH low · supply from 27269","kind":"up","strong":True},
 {"p":[27201.5],"label":"July ETH low","kind":"ref"},
 {"p":[27137],"label":"week high · LAAF monitor","kind":"ref"},
 {"p":[26948,26969],"label":"","kind":"up"},
 {"p":[26669,26718],"label":"Fri spike base 26697 · key decision","kind":"pivot","strong":True},
 {"p":[26504,26569],"label":"","kind":"pivot","strong":True},
 {"p":[26369,26408],"label":"prior ATH","kind":"pivot","strong":True},
 {"p":[26146,26208],"label":"bull RTH gap · Fri low 26208.5","kind":"pivot"},
 {"p":[25931,25969],"label":"hold/LBAF ok for bulls","kind":"down","strong":True},
 {"p":[25687,25730],"label":"2026 RTH open","kind":"down"},
 {"p":[25438,25493],"label":"2026 ETH open","kind":"down","strong":True},
 {"p":[24969,25027],"label":"range low · two weekly lows","kind":"down","strong":True},
 {"p":[24926],"label":"LBAF monitor · April gap top","kind":"ref"},
 {"p":[24769,24796],"label":"","kind":"down"},
 {"p":[24691,24709],"label":"","kind":"down"}]
nq_marks = [
 {"t":pd.Timestamp("2026-11-16 15:35",tz=tz),"y":27234.75,"label":"MON 11/16: 27588-622 rejected → 27234.75","dy":-330,"dx":-10},
 {"t":pd.Timestamp("2026-11-19 09:50",tz=tz),"y":27838.0,"label":"THU 11/19: gap to 27838 sold → 26559","dy":230,"dx":-75},
 {"t":pd.Timestamp("2026-11-20 15:55",tz=tz),"y":24976.5,"label":"FRI 11/20: trend day down, spike low 24976.5","dy":-250,"dx":-95},
 {"t":pd.Timestamp("2026-11-23 09:30",tz=tz),"y":27137.0,"label":"MON: limit-up on news → 27137, under the July low","dy":560,"dx":-75},
 {"t":pd.Timestamp("2026-11-25 09:45",tz=tz),"y":25027.5,"label":"WED: gap down → 25027.5, range low held → 26169.5","dy":-520,"dx":-60},
 {"t":pd.Timestamp("2026-11-27 12:55",tz=tz),"y":26816.0,"label":"FRI: gap held 26208.5 → spike 26816 (weekly VPOC); no new week high","dy":1250,"dx":-80},
 {"t":pd.Timestamp("2026-11-30 15:50",tz=tz),"y":27239.5,"label":"MON 11/30: above 27137 and 27201.5, closed back below; box 26893-27239.5","dy":640,"dx":-85},
 {"t":pd.Timestamp("2026-12-01 15:45",tz=tz),"y":27613.25,"label":"TUE 12/1: held 27137 → 27613 (May low)","dy":100,"dx":-75},
 {"t":pd.Timestamp("2026-12-02 10:25",tz=tz),"y":27239.0,"label":"WED 12/2: inside day 27239-27553; 27240-65 held","dy":-300,"dx":-120},
 {"t":pd.Timestamp("2026-12-03 12:50",tz=tz),"y":27792.75,"label":"THU 12/3: ON low 27012 → week high 27792.75","dy":560,"dx":-90},
 {"t":pd.Timestamp("2026-12-04 15:25",tz=tz),"y":26818.75,"label":"FRI 12/4: NFP; sold from 27306 → 26818.75, back in the prior wk range","dy":-560,"dx":-95}]
charts.weekly("NQ", nq_lv, NQ, s, e, "charts/2026-W49_NQ_weekly.png",
              "NQ weekly  ·  11/16 – Fri 12/4  ·  week of 11/29 plan", profile_ranges=[w8, w9], marks=nq_marks, d5prof=NQ5)
print("ok")
