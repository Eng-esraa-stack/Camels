# حوادث الجمال على الطرق - جنوب سيناء
# Camel–Vehicle Collisions on South Sinai Roads

بيانات موحدة ومنظفة لحوادث تصادم المركبات بالجمال على طرق جنوب سيناء (2021-05-05 إلى 2026-11-17)، مجمّعة من تقارير هيئة الإسعاف المصرية - فرع جنوب سيناء. جاهزة لبناء لوحات المؤشرات (Azure / Power BI / Grafana وغيرها).

A cleaned, unified dataset of 41 camel–vehicle collisions on South Sinai roads, compiled from Egyptian Ambulance Organization (South Sinai branch) reports. Dashboard-ready.

## الملفات / Files

| الملف | الوصف |
|---|---|
| `data/camel_accidents.csv` | الجدول الرئيسي، صف لكل حادث، عناوين إنجليزية، UTF-8 |
| `data/camel_accidents.geojson` | نفس البيانات كنقاط جغرافية (GitHub يعرضها كخريطة مباشرة) |
| `data/camel_accidents.xlsx` | نسخة إكسل بعناوين عربية + ملخص + قاموس + سجل تعديلات |
| `data/ambulance_reports.csv` | 5 بلاغات إسعاف مع زمن الاستجابة (بدون بيانات شخصية) |
| `docs/data_dictionary.md` | شرح الأعمدة وجدول توحيد المستشفيات |
| `docs/change_log.md` | كل التصحيحات التي أُجريت على الملفات الأصلية |

## الربط بلوحة المؤشرات / Connecting a dashboard

استخدم الرابط المباشر للملف (غيّر `USER` و`REPO` باسمك واسم المستودع):

```
https://raw.githubusercontent.com/USER/REPO/main/data/camel_accidents.csv
```

- **Power BI:** Get Data ← Web ← الصق الرابط.
- **Azure Data Explorer:** `.ingest into table Accidents (h'<الرابط>') with (format='csv', ignoreFirstRecord=true)`
- أي تحديث يُرفع على GitHub يظهر في اللوحة عند تحديث البيانات.

## ملخص / Summary

| السنة | الحوادث | المصابون | الوفيات |
|---|---|---|---|
| 2021 | 7 | 40 | 1 |
| 2022 | 9 | 22 | 0 |
| 2023 | 9 | 29 | 2 |
| 2024 | 6 | 16 | 0 |
| 2025 | 1 | 2 | 0 |
| 2026 | 9 | 11 | 1 |
| **الإجمالي** | **41** | **120** | **4** |

## تنبيهات جودة البيانات

- بيانات 2025 تحتوي حادثة واحدة فقط وقد تكون غير مكتملة.
- جنسية المصابين غير متوفرة في بيانات 2021-2022 (أعمدة `*_unclassified`).
- المدينة في بيانات 2021-2022 مستنتجة من الموقع.
- التفاصيل الكاملة في `docs/change_log.md`.

## الخصوصية

لا تحتوي البيانات على أسماء أشخاص ولا أرقام لوحات سيارات.

## الترخيص

لم يُحدد ترخيص بعد. أضف ملف `LICENSE` يناسبك (مثل CC BY 4.0 للبيانات) قبل النشر العام.
