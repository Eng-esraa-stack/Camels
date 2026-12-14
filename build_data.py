# -*- coding: utf-8 -*-
"""يدمج ملفات الإكسل في data.js و incidents.csv. شغّله:  python build_data.py <مجلد ملفات الإكسل>"""
import sys, json, csv, re, datetime as dt, openpyxl
SRC = sys.argv[1] if len(sys.argv) > 1 else "."
def wb(name): return openpyxl.load_workbook(f"{SRC}/{name}", data_only=True).worksheets[0]
n = lambda v: v if isinstance(v, (int, float)) else 0
def num(v):
    if isinstance(v, (int, float)): return float(v)
    return float(re.sub(r"[^\d.]", "", str(v)))
def hosp(raw):
    s = (raw or "").replace("\n", " ").strip()
    if not s: return "غير مسجل"
    for k, l in [("لا يوجد", "لا مصابين"), ("رفض", "رفض النقل"), ("رافض", "رفض النقل"), ("الرفض", "رفض النقل"),
                 ("فيروز", "الطور"), ("طور", "الطور"), ("رديس", "أبو رديس"), ("سدر", "رأس سدر"),
                 ("شرم", "شرم الشيخ"), ("دهب", "دهب"), ("نويبع", "نويبع")]:
        if k in s: return l if l in ("لا مصابين", "رفض النقل") else "مستشفى " + l
    return s
def vehicle(t):
    for k, l in [("اتوبيس", "أتوبيس"), ("ميكروباص", "ميكروباص"), ("ربع نقل", "ربع نقل"), ("نقل", "نقل"),
                 ("تاكسي", "تاكسي"), ("ملاكي", "ملاكي")]:
        if k in t: return l
    return "سيارة غير محددة"
def rec(**k):
    r = dict(vehicles=None, inj_egy=0, inj_for=0, inj_arab=0, inj_unspec=0, dead_egy=0, dead_for=0, dead_arab=0,
             dead_unspec=0, road="غير محدد", type="تصادم", note="", amb_ref=None, amb_called=None, amb_arrived=None,
             resp_min=None, amb_count=None, geo_check=False)
    r.update(k); return r
out = []
# 1) ملف بلاغات 2021-2022 (التواريخ المخزنة كـ datetime كانت مقلوبة يوم/شهر)
for r in wb("بلاغات_حوادث_الجمال1.xlsx").iter_rows(min_row=4, values_only=True):
    if not r[0]: continue
    d = r[1]
    d = dt.date(d.year, d.day, d.month) if isinstance(d, dt.datetime) else dt.datetime.strptime(d.strip(), "%d/%m/%Y").date()
    s = str(r[5] or ""); inj = r[4]; dead = 0
    if isinstance(inj, str): dead = 1 if "جثة" in inj else 0; inj = int(re.match(r"\d+", inj).group())
    txt = f"{r[6]} {r[2]}"
    city = "رأس سدر" if any(k in txt for k in ["عيون", "جبس", "ابوصويرة"]) or "سدر" in s else \
           "شرم الشيخ" if "شرم" in s or "الطريق الجديد15" in txt.replace(" ", "") or "قبل شرم" in txt or "الطريق الجدي قبل" in txt else \
           "نويبع" if "نويبع" in txt else "طور سيناء" if "كاترين" in txt else "غير محدد"
    out.append(rec(date=d, source="بلاغات 2021-2022", place=r[2].strip(), lat=num(r[8]), lon=num(r[9]), city=city,
        vehicles=r[3], inj_unspec=inj, dead_unspec=dead, inj_egy=0, hospital=hosp(s), vehicle=vehicle(txt),
        road="دولى" if "الطريق الجديد" in txt or "الطريق الجدي" in txt else "غير محدد"))
# 2) الملف التفصيلي (2022-2023 فقط؛ 2024 تؤخذ من ملف 2024)
for r in wb("حوادث_الجمال-تفصيلى.xlsx").iter_rows(min_row=2, values_only=True):
    if not r[0] or r[0].year >= 2024: continue
    la, lo = [float(x) for x in r[16].split(",")]
    out.append(rec(date=r[0].date(), source="التفصيلي 2022-2023", place=" ".join(r[1].split()), lat=la, lon=lo, city=r[15].replace("أبورديس", "أبو رديس"),
        road=["ساحلى", "دولى", "داخلى"][[n(x) > 0 for x in r[2:5]].index(True)],
        type=["تصادم", "انقلاب", "انحراف"][[n(x) > 0 for x in r[5:8]].index(True)],
        inj_egy=n(r[8]), inj_for=n(r[9]), inj_arab=n(r[10]), dead_egy=n(r[11]), dead_for=n(r[12]), dead_arab=n(r[13]),
        hospital=hosp(r[14]), vehicle=vehicle(r[1])))
# 3) ملفات 2024 / 2025 / 2026
for f in ["حوادث_الجمال_2024.xlsx", "حوادث_الجمال_2025.xlsx", "حوادث_الجمال_2026.xlsx"]:
    for r in wb(f).iter_rows(min_row=3, values_only=True):
        if not isinstance(r[0], int): continue
        fo = lambda v: int(re.match(r"\d+", v).group()) if isinstance(v, str) else n(v)
        out.append(rec(date=r[1].date(), source=f[-9:-5], place=" ".join(r[4].split()), lat=float(r[2]), lon=float(r[3]),
            city=r[18], road=["ساحلى", "دولى", "داخلى"][[n(x) > 0 for x in r[5:8]].index(True)],
            type=["تصادم", "انقلاب", "انحراف"][[n(x) > 0 for x in r[8:11]].index(True)],
            inj_egy=n(r[11]), inj_for=fo(r[12]), inj_arab=n(r[13]), dead_egy=n(r[14]), dead_for=n(r[15]), dead_arab=n(r[16]),
            hospital=hosp(r[17]), vehicle=vehicle(" ".join(r[4].split())),
            note="الأجنبي: " + r[12].split("(")[1].rstrip(")") if isinstance(r[12], str) else ""))
# 4) بيانات هيئة الإسعاف (من ملف txt) تُضاف على الحوادث المطابقة. أسماء المصابين غير مضمّنة عمدًا.
AMB = {  # (التاريخ المسجّل في الإكسل): (تاريخ البلاغ الفعلي, رقم البلاغ, المصدر, بلاغ, وصول, عدد سيارات الإسعاف, ملاحظة)
 "2025-07-14": ("2025-07-14", None, "مباشر", "21:21", "21:29", 3, ""),
 "2026-01-09": ("2026-01-09", "3498220", "راية", "09:16", "09:23", 1, "تقرير الإسعاف بلا تاريخ؛ طُوبق بالمكان"),
 "2026-03-18": ("2026-03-18", "3662371", "راية", "05:36", "05:44", 1, "توقيت الوصول في التقرير مكتوب «م»؛ اعتُبر صباحًا"),
 "2026-04-08": ("2026-04-08", "3709556", "النجدة بشرم الشيخ", "05:03", "05:10", 2, "التقرير: مصاب واحد (مبدئي) بينما الإكسل: 2"),
 "2026-06-16": ("2026-05-16", "3881945", "راية", "00:48", "01:03", 3, "الإكسل مسجّل 16/6/2026 وتقرير الإسعاف 16/5/2026؛ اعتُمد تاريخ التقرير"),
}
for r in out:
    k = r["date"].isoformat()
    if k in AMB and r["source"] in ("2025", "2026"):
        d, ref, src, a, b, c, note = AMB[k]
        h = lambda t: int(t[:2]) * 60 + int(t[3:])
        r.update(date=dt.date.fromisoformat(d), amb_ref=ref, amb_called=a, amb_arrived=b, amb_count=c,
                 resp_min=h(b) - h(a) if h(b) >= h(a) else h(b) + 1440 - h(a), note=(r["note"] + " " + note).strip())
# 5) تصحيحات الإحداثيات
for r in out:
    k = r["date"].isoformat()
    if k == "2026-04-22":  # الإحداثي الأصلي لمطار شرم الشيخ بينما الحادث أمام مطار الطور (28.2083, 33.6458)
        r.update(lat=28.2083, lon=33.6458, note=(r["note"] + " صُحّح الإحداثي: كان يشير لمطار شرم الشيخ والحادث أمام مطار الطور.").strip())
    if k in ("2022-07-05", "2023-09-12", "2023-01-04"):
        r["geo_check"] = True
        r["note"] = (r["note"] + " موقع تقريبي: الإحداثي لا يطابق وصف المكان، يحتاج مراجعة.").strip()
out.sort(key=lambda r: r["date"])
for i, r in enumerate(out, 1):
    r["id"] = i; r["year"] = r["date"].year; r["month"] = r["date"].month; r["date"] = r["date"].isoformat()
    r["inj_total"] = sum(r[k] for k in ("inj_egy", "inj_for", "inj_arab", "inj_unspec"))
    r["dead_total"] = sum(r[k] for k in ("dead_egy", "dead_for", "dead_arab", "dead_unspec"))
open("data.js", "w", encoding="utf-8").write("const INCIDENTS = " + json.dumps(out, ensure_ascii=False, indent=1) + ";\n")
with open("incidents.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(out[0].keys())); w.writeheader(); w.writerows(out)
print(len(out), "incidents;", sum(r["inj_total"] for r in out), "injured;", sum(r["dead_total"] for r in out), "dead")
from collections import Counter; print(sorted(Counter(r["year"] for r in out).items())); print(Counter(r["city"] for r in out))
