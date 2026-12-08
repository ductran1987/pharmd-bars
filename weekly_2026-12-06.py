"""Weekly chart spec for the week of 12/6 (letter dated 12/5). Run: python weekly_2026-12-06.py"""
import charts, pandas as pd
tz = "America/New_York"
ES, NQ = charts.load_1h("ES"), charts.load_1h("NQ")
ES5, NQ5 = charts.load("ES"), charts.load("NQ")
s = pd.Timestamp("2026-11-19 09:30", tz=tz); e = pd.Timestamp("2026-12-08 16:15", tz=tz)
w8 = ("wk 11/23", pd.Timestamp("2026-11-22 18:00", tz=tz), pd.Timestamp("2026-11-27 13:00", tz=tz))
w9 = ("wk 11/29", pd.Timestamp("2026-11-29 18:00", tz=tz), pd.Timestamp("2026-12-04 16:00", tz=tz))
w10 = ("Mon-Tue", pd.Timestamp("2026-12-06 18:00", tz=tz), e)

es_lv = [
 {"p":[7538],"label":"11/15 wk RTH high 7538.75 · top of the mother bar","kind":"ref"},
 {"p":[7490,7504],"label":"context decides","kind":"up","strong":True},
 {"p":[7461,7469],"label":"LAAF monitor · less keen to short now","kind":"up","strong":True},
 {"p":[7436,7438],"label":"LAAF monitor · poor high 7438.25","kind":"up"},
 {"p":[7412,7420],"label":"last wk VPOC · magnet","kind":"up"},
 {"p":[7388,7396],"label":"split last wk's distributions · Fri sellers","kind":"up","strong":True},
 {"p":[7346,7350],"label":"checkpoint · Fri A-singles above","kind":"up"},
 {"p":[7308,7322],"label":"Fri closed just below · reclaim = higher","kind":"pivot","strong":True},
 {"p":[7278],"label":"last wk low 7278.25 · LBAF monitor","kind":"ref"},
 {"p":[7240,7247],"label":"","kind":"down"},
 {"p":[7214,7223],"label":"top of the higher-low zone","kind":"down","strong":True},
 {"p":[7177,7182],"label":"bottom of the higher-low zone","kind":"down"},
 {"p":[7140,7152],"label":"last line of defense","kind":"down","strong":True},
 {"p":[7079,7089],"label":"","kind":"down"},
 {"p":[7031,7043],"label":"","kind":"down"},
 {"p":[6999,7003],"label":"","kind":"down","strong":True},
 {"p":[6982],"label":"11/22 wk low 6982.5","kind":"ref"},
 {"p":[6947,6955],"label":"","kind":"down"}]
es_marks = [
 {"t":pd.Timestamp("2026-11-20 15:55",tz=tz),"y":6898.0,"label":"FRI 11/20: spike low 6898","dy":-40,"dx":-20},
 {"t":pd.Timestamp("2026-11-25 09:45",tz=tz),"y":6982.5,"label":"WED 11/25: 6982.5 higher low","dy":-70,"dx":-60},
 {"t":pd.Timestamp("2026-11-30 10:30",tz=tz),"y":7314.5,"label":"MON 11/30: 7308-22 held (7314.5)","dy":-150,"dx":-60},
 {"t":pd.Timestamp("2026-12-02 09:55",tz=tz),"y":7438.25,"label":"WED 12/2: exhaustion poor high 7438.25","dy":90,"dx":-90},
 {"t":pd.Timestamp("2026-12-03 07:55",tz=tz),"y":7315.5,"label":"THU 12/3: ON flush 7315.5, 7308-22 held again","dy":-215,"dx":-80},
 {"t":pd.Timestamp("2026-12-04 15:25",tz=tz),"y":7278.25,"label":"FRI 12/4: NFP; 7388-96 defended from below, 7308-22 lost → 7278.25","dy":-330,"dx":-95},
 {"t":pd.Timestamp("2026-12-07 14:55",tz=tz),"y":7209.5,"label":"MON 12/7: 7240-47 + 7214-23 hit; poor low 7209.5","dy":-170,"dx":-70},
 {"t":pd.Timestamp("2026-12-08 09:50",tz=tz),"y":7277.5,"label":"TUE 12/8: LAAF of Mon high 7277.5 → 7212.75; box","dy":-265,"dx":-70}]
charts.weekly("ES", es_lv, ES, s, e, "charts/2026-W50_ES_weekly.png",
              "ES weekly  ·  11/19 – Tue 12/8  ·  week of 12/6 plan", profile_ranges=[w9, w10], marks=es_marks, d5prof=ES5)

nq_lv = [
 {"p":[28400,28443],"label":"LAAF monitor","kind":"up","strong":True},
 {"p":[28200,28233],"label":"failed-reclaim monitor","kind":"up","strong":True},
 {"p":[28096,28129],"label":"LAAF monitor · AVWAP from ATH","kind":"up","strong":True},
 {"p":[27793,27838],"label":"LAAF monitor · 3-week balance top","kind":"up"},
 {"p":[27588,27622],"label":"LAAF monitor","kind":"up","strong":True},
 {"p":[27425,27458],"label":"","kind":"up"},
 {"p":[27313,27339],"label":"Fri RTH high 27306.75","kind":"up","strong":True},
 {"p":[27201.5],"label":"","kind":"ref"},
 {"p":[26948,26969],"label":"Fri VPOC · start point","kind":"pivot"},
 {"p":[26818.75],"label":"Fri low · LBAF monitor","kind":"ref"},
 {"p":[26669,26718],"label":"best hold for bulls (to 26504-569)","kind":"down","strong":True},
 {"p":[26504,26569],"label":"","kind":"down","strong":True},
 {"p":[26369,26408],"label":"top of the higher-low zone · prior ATH","kind":"down","strong":True},
 {"p":[26146,26208],"label":"bull RTH gap","kind":"down"},
 {"p":[25931,25969],"label":"bottom of the higher-low zone","kind":"down","strong":True},
 {"p":[25687,25730],"label":"","kind":"down"},
 {"p":[25438,25493],"label":"","kind":"down","strong":True},
 {"p":[24969,25027],"label":"LBAF monitor · double bottom","kind":"down","strong":True}]
nq_marks = [
 {"t":pd.Timestamp("2026-11-25 09:45",tz=tz),"y":25027.5,"label":"11/20 + 11/25: double bottom 24976.5 / 25027.5","dy":-200,"dx":-60},
 {"t":pd.Timestamp("2026-11-30 10:30",tz=tz),"y":26892.75,"label":"MON 11/30: 26893 low; 26948-69 not reached again","dy":-700,"dx":-70},
 {"t":pd.Timestamp("2026-12-01 15:45",tz=tz),"y":27613.25,"label":"TUE-WED: 27588-622 stiff resistance","dy":330,"dx":-95},
 {"t":pd.Timestamp("2026-12-03 12:50",tz=tz),"y":27792.75,"label":"THU 12/3: excess high 27792.75, just under 27838","dy":560,"dx":-90},
 {"t":pd.Timestamp("2026-12-04 15:25",tz=tz),"y":26818.75,"label":"FRI 12/4: NFP; RTH wk low 26818.75, 3 above the 11/27 high","dy":-1050,"dx":-95},
 {"t":pd.Timestamp("2026-12-07 13:00",tz=tz),"y":26373.5,"label":"MON 12/7: all 3 targets hit; poor low 26373.5","dy":-960,"dx":-70},
 {"t":pd.Timestamp("2026-12-08 09:50",tz=tz),"y":26821.5,"label":"TUE 12/8: gap-fill reversal at 26821.5; low 26482","dy":-1235,"dx":-70}]
charts.weekly("NQ", nq_lv, NQ, s, e, "charts/2026-W50_NQ_weekly.png",
              "NQ weekly  ·  11/19 – Tue 12/8  ·  week of 12/6 plan", profile_ranges=[w9, w10], marks=nq_marks, d5prof=NQ5)
print("ok")
