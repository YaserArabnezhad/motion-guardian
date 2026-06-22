# Offline Rule Validation Tool — Climbing MVP

> **این یک ابزار آفلاین اعتبارسنجی است — نه محصول.** هیچ UI، هیچ هشدار زنده، هیچ backend و هیچ database ندارد. فقط ویدئوهای ضبط‌شده را تحلیل می‌کند تا تصمیم بگیریم کدام قاعده در `mvp-rule-engine-contract.yaml` واقعاً قابل‌تشخیص است.
>
> **اصل حاکم:** در هشدار زنده، سکوت بهتر از هشدار غلط است. اگر confidence پایین، occlusion، زاویهٔ نامعتبر دوربین، یا احتمال تکنیک مشروع وجود داشته باشد، قاعده **audio تولید نمی‌کند**؛ فقط در خروجی ثبت می‌شود که چرا skip/downgrade شد.

## نصب وابستگی‌ها (حداقلی)

```bash
pip install mediapipe opencv-python pandas pyyaml
# برای متن فارسی روی ویدئوی overlay (اختیاری ولی توصیه‌شده):
pip install pillow arabic-reshaper python-bidi
```

پایتون ۳٫۹–۳٫۱۱ توصیه می‌شود (سازگاری mediapipe).

### فارسی‌سازی خروجی‌ها
- گزارش‌های HTML (`report.html`، `decision_report.html`، `review_contact_sheet.html`) همگی **فارسی و راست‌به‌چپ** (`lang="fa" dir="rtl"`) با فونت Vazirmatn (از CDN، با fallback سیستمی) هستند.
- **متن روی ویدئوی overlay:** OpenCV نمی‌تواند خط فارسی را شکل‌دهی کند، پس متن فارسی با Pillow + arabic-reshaper + python-bidi و یک **فونت فارسی** رندر می‌شود. یک فایل `Vazirmatn-Regular.ttf` را در `tools/validation/fonts/` بگذار (یا مسیرش را در متغیر محیطی `HAREKAT_FA_FONT` بده). اگر فونت/کتابخانه نبود، ابزار **خودکار به متن کوتاه انگلیسی fallback می‌کند** و هرگز crash نمی‌کند.
- `rule_id`ها، ستون‌های CSV، و schema داخلی انگلیسی می‌مانند (برای سازگاری parser و rerun).

## ویدئوها کجا قرار بگیرند

```
tools/validation/
  videos/              <- ویدئوهای تمرین را اینجا بگذار (.mp4 .mov .avi .mkv .m4v)
  annotations/         <- (اختیاری) برچسب مربی/فیزیو، یک فایل JSON به ازای هر ویدئو
```

نام فایل annotation باید با نام ویدئو یکی باشد: `athlete01.mp4` → `annotations/athlete01.json`.

## اجرا

```bash
cd tools/validation
python analyze_video.py \
  --videos ./videos \
  --contract ../../mvp-rule-engine-contract.yaml \
  --annotations ./annotations \
  --out ../../outputs/validation_reports
```

اگر بدون آرگومان اجرا شود، همین مسیرهای پیش‌فرض را می‌گیرد.

## انتخاب backend تشخیص بدن (رایگان، open-source، محلی)

دو backend رایگان و Apache-2.0 موجود است (جزئیات لایسنس در `TECH_LICENSE_REVIEW.md`):

- **`legacy`** — `mediapipe.solutions.pose` (backend فعلی، پیش‌فرض). نیازی به دانلود مدل ندارد.
- **`landmarker`** — MediaPipe Pose Landmarker (Tasks API)؛ خروجی `presence` و world-landmark متریک هم می‌دهد و با مسیر آیندهٔ موبایل/وب هم‌خوان است.

```bash
python analyze_video.py --pose-backend legacy        # پیش‌فرض، رفتار فعلی
python analyze_video.py --pose-backend landmarker     # backend جدید (نیازمند مدل)
```

### دانلود مدل Pose Landmarker (یک‌بار، محلی)
```bash
python download_models.py
# مدل اینجا ذخیره می‌شود:
#   tools/validation/models/mediapipe/pose_landmarker_full.task
```
اگر اینترنت محدود بود، اسکریپت crash نمی‌کند؛ آدرس دانلود دستی را چاپ می‌کند. اگر هنگام اجرا با `--pose-backend landmarker` مدل نبود، ابزار crash نمی‌کند و می‌گوید:
```
[!] مدل Pose Landmarker پیدا نشد. ابتدا این دستور را اجرا کن:
    python tools/validation/download_models.py
```
پیش‌فرض تا اثبات برتری در مقایسه، **`legacy`** می‌ماند.

## مقایسهٔ دو backend
```bash
python analyze_video.py --compare-backends
```
هر دو backend را روی ویدئوهای تست اجرا و گزارش فارسی/RTL می‌سازد:
`outputs/validation_reports/backend_comparison.html` و `backend_comparison.json` —
شامل میانگین دیده‌شدن، درصد بدن کامل، اختلاف زاویهٔ آرنج، اختلاف مرکز لگن، تعداد fire/skip هر قاعده،
تعداد harness_suspect، و پیشنهاد اینکه برای هر قاعده کدام backend بهتر است.

## فرمت annotation مربی/فیزیوتراپیست

اسکیمای کامل در `sample_annotations_schema.json`. حداقل ساده: لیستی از بازه‌های زمانی برچسب‌خورده.

```json
{
  "video": "athlete01.mp4",
  "annotator_role": "coach",
  "annotations": [
    {"start_s": 12.0, "end_s": 18.5, "label": "risk", "rule_id": "RC-ELB-01", "note": "آویزان روی بازوی خم بدون پیشروی"},
    {"start_s": 22.0, "end_s": 27.0, "label": "legit_technique", "rule_id": "RC-ELB-01", "technique_type": "lock_off", "note": "lock-off سخت؛ بازوی خم درست است"},
    {"start_s": 40.0, "end_s": 47.0, "label": "user_state", "technique_type": "rest", "note": "shake-out روی گیرهٔ خوب"}
  ]
}
```

- `label: risk` = لحظه‌ای که قاعده **باید** بگیرد (برای محاسبهٔ recall).
- `label: legit_technique` = تکنیک مشروع که قاعده **نباید** بگیرد (برای محاسبهٔ false-positive). `technique_type` مثل flag/rest/lock_off/dyno/foot_swap.
- `label: user_state` = حالت‌هایی مثل rest/chalk_up/shake_out/crux؛ در این بازه‌ها هشدارهای تکنیکی سرکوب می‌شوند (سکوت).

برچسب مربی (تکنیک) و فیزیوتراپیست (ریسک بیومکانیکی) می‌توانند دو فایل جدا با همان نام ویدئو در دو پوشهٔ مجزا باشند؛ هر بار با `--annotations` مسیر مربوطه را بده.

## خروجی‌ها کجا ذخیره می‌شوند (Review Pack)

```
outputs/validation_reports/
  <video>.overlay.mp4         <- ویدئو با skeleton + زاویه + hip/foot + وضعیت rule + دلیل سکوت + بنر FIRE
  review_contact_sheet.html   <- فریم‌های مهم (fire / skip / harness / silence) برای قضاوت سریع
  clips/                      <- کلیپ ۳ثانیه‌قبل..event..۳ثانیه‌بعد برای هر fire/near-fire
  <video>_frames/             <- تصاویر contact sheet
  annotations_template.csv    <- قالب قابل‌پرکردن (با detectionهای ابزار پیش‌پر شده)
  report.html                 <- تصمیم موقت هر قاعده + دلایل سکوت/skip
  summary.json                <- خلاصهٔ تجمیعی همهٔ ویدئوها
  <video>.frames.csv          <- سیگنال هر فریم (زاویهٔ آرنج، hip، offset، confidence، harness_suspect)
  <video>.rules.json          <- fireها + near-fireها + skipها به ازای هر قاعده
```

### خروجی PDF تصویری (نسخهٔ قابل چاپ/ارسال)
بعد از اجرا، اگر Google Chrome / Chromium / Microsoft Edge روی سیستم نصب باشد، از **همان HTML فارسی/RTL** نسخهٔ PDF هم ساخته می‌شود (منبع حقیقت همان HTML است؛ PDF فقط چاپ آن است):

```
report.pdf · review_contact_sheet.pdf · decision_report.pdf
```

PDFها **تصویرمحورند، نه فقط جدول**: فریم‌های مهم (با اسکلت/overlay) به‌صورت PNG در `outputs/validation_reports/assets/` ذخیره و داخل HTML/PDF جاسازی می‌شوند.
- `report.pdf`: عنوان، اصل حاکم، خلاصهٔ ویدئوها، مسیر ویدئوی overlay، جدول تصمیم هر قاعده، و **گالری تصاویر منتخب** (فعال‌شدن، نزدیک به فعال‌شدن، احتمال خطای هارنس، اطمینان پایین/پوشیدگی، سکوت مهم) + سلب‌مسئولیت.
- `review_contact_sheet.pdf`: برای هر فریم یک **کارت** شامل تصویر + نام ویدئو + زمان + `rule_id` + وضعیت (فعال شد/نزدیک/سکوت/رد) + دلیل + اطمینان + **جای خالی نظر مربی و فیزیوتراپیست**.
- اگر تصویری لود نشد، به‌جای خرابی نوشته می‌شود «تصویر در دسترس نیست». ویدئو داخل PDF پخش نمی‌شود؛ فقط فایل `<video>.overlay.mp4` جداست و مسیرش ذکر می‌شود.

- روش: headless print-to-pdf مرورگر؛ فارسی/RTL و layout حفظ می‌شود (اگر فونت CDN آفلاین لود نشد، fallback سیستمی sans-serif کافی است).
- مسیرهای مک به‌صورت خودکار بررسی می‌شوند؛ یا مرورگر دلخواه را با `HAREKAT_PDF_BROWSER=/path/to/chrome` بده.
- اگر مرورگری پیدا نشد، ابزار **crash نمی‌کند**؛ پیام می‌دهد و HTMLها باقی می‌مانند.
- غیرفعال‌کردن: `--no-pdf`.

### معنای overlay
- خط‌های سفید = skeleton؛ نقاط رنگی = landmark (سبز≥۰٫۷، زرد≥۰٫۵، قرمز<۰٫۵ visibility).
- عدد کنار آرنج = زاویهٔ آرنج. نقطهٔ نارنجی = hip-center، سبز = feet-mid، خط بین‌شان = lateral offset (barn-door).
- پنل بالا-چپ: وضعیت هر قاعده (QUALIFY / SILENT + دلیل) و اخطار HARNESS-SUSPECT.
- بنر پایین (قرمز/نارنجی): fire — و اینکه به audio می‌رسید یا detection بوده ولی صدا throttle شده.

## مرحلهٔ ۲ — rerun با annotation (تصمیم نهایی)

بعد از اینکه مربی/فیزیوتراپیست `annotations_template.csv` را پر کردند (راهنما: `ANNOTATION_GUIDE_fa.md`):

```bash
python analyze_video.py --annotations-csv ../../outputs/validation_reports/annotations_template.csv
```

خروجی `decision_report.html` می‌دهد: precision / recall / false-positive / missed و توصیهٔ هر قاعده
(KEEP_LIVE_AUDIO / DOWNGRADE_TO_VISUAL / DOWNGRADE_TO_REPORT / DEFER / REJECT).

غیرفعال‌کردن خروجی‌های سنگین در صورت نیاز: `--no-overlay --no-clips --no-contact`.

## چه چیزی محاسبه می‌شود

به ازای هر فریم: landmarkهای MediaPipe Pose + visibility، زاویهٔ آرنج، hip-center، lateral offset (شاخص barn-door)، شاخص heuristic سوگیری هارنس روی لگن، dwell/fluency.

به ازای هر قاعده: تعداد فعال‌شدن، بازه‌های زمانی، میانگین confidence، اینکه به audio رسید یا فقط visual/report، و تعداد + دلیل skip شدن (confidence پایین، occlusion، harness، تکنیک مشروع، cooldown/فرکانس).

اگر annotation موجود باشد: precision، recall، و نرخ false-positive واقعی.

## معیار قبولی قاعده (پیش‌فرض قابل‌تست)

| تصمیم | شرط |
|---|---|
| **KEEP_LIVE_AUDIO** | FP ≤ ۵٪ **و** recall ≥ ۶۰٪ **و** confidence کافی |
| **DOWNGRADE_TO_VISUAL** | FP بین ۵٪ تا ۱۵٪ (یا سوگیری هارنس برای قواعد لگن‌محور) |
| **DOWNGRADE_TO_REPORT** | FP بالاتر از ۱۵٪ |
| **DEFER** | بیشتر فریم‌ها به‌خاطر confidence/occlusion/harness skip شده‌اند، یا annotation نیست |
| **REPORT_ONLY / REJECT** | طبق قرارداد (مثلاً crimp انگشت، dyskinesis کتف) |

این آستانه‌ها در بالای `rule_runner.py` (`DEFAULTS`, `AUDIO_FREQ`) و `report_writer.py` (`FP_AUDIO`, `FP_VISUAL`, `RECALL_MIN`) قابل‌تنظیم‌اند. قاعدهٔ precision-first: اگر مجبور به انتخاب بین کاهش FP و کاهش recall شدی، **FP را قربانی نکن**.

## محدودیت‌های صادقانهٔ این ابزار

- **سوگیری هارنس** اینجا یک heuristic است (visibility پایین لگن یا موقعیت ناممکن لگن)؛ اندازه‌گیری واقعی نیاز به جفت‌ویدئوی «با هارنس / بدون هارنس» روی همان حرکت دارد (طبق `Video-Validation-Protocol-سند.md`).
- **تشخیص shake-out و flag** هنوز کامل پیاده نشده؛ فعلاً از طریق برچسب `user_state` و `legit_technique` در annotation اعمال می‌شود (سکوت).
- **RC-FOOT-01** نیاز به detector زمانی reposition دارد؛ فعلاً visual-only گزارش می‌شود، نه fire.
- MediaPipe Pose تک‌نفره است؛ برای سناریوی سالن چندنفره این ابزار کافی نیست.

## فایل‌های ماژول
- `analyze_video.py` — نقطهٔ ورود؛ خواندن ویدئو، اجرای MediaPipe، نوشتن خروجی.
- `metrics.py` — توابع خالص محاسبهٔ سیگنال از landmark.
- `rule_runner.py` — اجرای قواعد YAML با گیتینگ سکوت‌محور.
- `report_writer.py` — CSV/JSON/HTML + precision/FP + توصیهٔ keep/downgrade.
