# Climbing MVP Rule Candidate Register — Gated Decisions
### نسخهٔ نهایی: شواهد × دوربین × ریسک هشدار غلط → تصمیم سخت

> **اصل محصول (حاکم بر کل این سند):** «در هشدار زنده، سکوت بهتر از هشدار غلط است.» در سنگ‌نوردی، هشدار غلط تمرکز ورزشکار را در لحظهٔ حساس به‌هم می‌زند و اعتماد به محصول را نابود می‌کند. پس هر قاعده با `false_positive_risk` بالا — حتی اگر علمی مهم باشد — تا وقتی با گیتینگ به نزدیکِ صفر نرسد، وارد هشدار زنده نمی‌شود.

این سند، register را با ۸ ستون گیتینگ و یک **تصمیم سخت چهارگانه** (`LIVE_ALERT_OK` / `REPORT_ONLY` / `DEFER` / `REJECT`) کامل می‌کند.
**فایل همراه:** `Rule-Candidate-Register-Gated.xlsx` — ۱۷ کاندید با تمام ستون‌های گیتینگ و تصمیم.

---

## چرا «سکوت > هشدار غلط» (پشتوانهٔ علمی)

سه ادبیات مستقل، همگی در یک جهت:

۱. **Guidance hypothesis (یادگیری حرکتی):** بازخورد زندهٔ پیوسته و پرتکرار، وابستگی ایجاد می‌کند و یادگیری بلندمدت را خراب می‌کند؛ بازخورد با فرکانس کم یا پس از تلاش، بهتر است. → بیشتر بازخورد باید به **گزارش پس از تمرین** منتقل شود، نه زنده.

۲. **Alarm fatigue:** وقتی نرخ هشدار کاذب بالا می‌رود، کاربر هشدارها را «غیرمعتبر» دسته‌بندی و نادیده می‌گیرد (در محیط بالینی ۸۵–۹۹٪ آلارم‌ها کاذب‌اند و بی‌پاسخ می‌مانند). در یک اپ مصرفی داوطلبانه، آستانهٔ تحمل **پایین‌تر** است — کاربر صرفاً هشدار را خاموش می‌کند.

۳. **عدم‌تقارن trust:** یک هشدار غلطِ برجسته، اعتماد را **بیشتر** از یک miss تخریب می‌کند (false alarm نمایان است و کاربر را مجبور به وارسی می‌کند؛ algorithm aversion باعث می‌شود خطای ماشین سخت‌تر بخشیده شود).

**ترجمهٔ عملیاتی:** کانال زنده باید high-precision، نادر، گیت‌شده و با لحن مربی‌گونه باشد. سقف: **حداکثر ~۱ کیو هر ۲۰–۳۰ ثانیه، ≤۲ در هر route، و صفر کیو حین حرکت crux.**

---

## گیت‌های سراسری هشدار زنده (روی هر قاعدهٔ LIVE اعمال می‌شوند)

- **confidence_gate:** visibility هر landmark لازم ≥ ۰٫۶۵ (برای سیگنال‌های لگن/پا ≥ ۰٫۷).
- **debounce:** ۸–۱۲ فریم متوالی واجد شرط (~۰٫۳ ثانیه)؛ با هر dropout، شمارنده ریست.
- **alert_frequency_limit:** حداکثر ~۱ کیو/۲۰–۳۰s؛ ≤۲ در هر route.
- **هرگز حین crux / حرکت متعهدانه / اوج تلاش** کیو نده.
- **لحن advisory** (مربی‌گونه، قابل‌رد)؛ بدون لحن alarm فوری.
- **baseline فردی** برای آستانه‌ها (نه ثابت جمعیتی).
- **هیچ قاعده‌ای بر اساس یک فریم یا یک زاویه** هشدار زنده نمی‌دهد.

---

## Register فشرده با تصمیم سخت

شمارش: **LIVE_ALERT_OK = ۵ · REPORT_ONLY = ۴ · DEFER = ۵ · REJECT = ۳** (جزئیات کامل ۸ ستون گیتینگ در Excel).

| id | الگوی پرریسک | pose | لباس | FP | trust | تصمیم |
|---|---|---|---|---|---|---|
| RC-HIP-01 | barn-door کنترل‌نشده | strong | low⚠ | medium | medium | **LIVE_ALERT_OK** |
| RC-ELB-01 | بازوی خم ایستا | strong | medium | high→low(گیت) | low | **LIVE_ALERT_OK** |
| RC-DWELL-01 | پامپ بدون رست | strong | high | high→low(گیت) | low | **LIVE_ALERT_OK** |
| RC-HIP-01b | وزن جداشده از پاها | strong | low⚠ | medium | medium | **LIVE_ALERT_OK** |
| RC-FOOT-01 | جابجایی مکرر پا | strong | medium | medium | low | **LIVE_ALERT_OK** |
| RC-FLU-01 | افت روانی حرکت | strong | high | high | low | REPORT_ONLY |
| RC-KNE-03 | heel-hook reach-off | proxy | medium | medium | medium | REPORT_ONLY |
| RC-KNE-02 | drop-knee/high-step عمیق | strong | medium | medium | low | REPORT_ONLY |
| RC-FIN-01 | شمارش foot-cut | proxy | medium | high | medium | REPORT_ONLY |
| RC-HIP-02 | وزن روی دست (عمق) | proxy | low | high | medium | DEFER |
| RC-KNE-01 | valgus زانو | proxy | low | high | high | DEFER |
| RC-TRK-01 | over-extension تنه | proxy | medium | high | medium | DEFER |
| RC-SHO-01 | shrug غیرفعال | proxy | high | high | high | DEFER |
| RC-FOOT-02 | فرود سفت/چرخشی | proxy | low | high | medium | DEFER |
| RC-FIN-02 | full-crimp انگشت | not_observable | low | high | high | REJECT |
| RC-WRI-01 | hyperextension مچ | proxy | low | high | medium | REJECT |
| RC-SCA-01 | dyskinesis کتف | proxy | high | high | high | REJECT |

⚠ RC-HIP-01 و RC-HIP-01b به landmark لگن وابسته‌اند که هارنس آن را جابجا می‌کند → LIVE فقط **مشروط** به اعتبارسنجی سوگیری هارنس در تست ویدئویی.

---

## چهار دستهٔ تصمیم

### ۱) LIVE_ALERT_OK (۵ قاعده)
قواعدی که evidence ≥ medium، pose strong، clothing ≥ medium (یا مشروط)، و FP با گیتینگ قابل‌کنترل به نزدیکِ صفر، با پیام کوتاه مربی‌گونه. → بخش پایانی.

### ۲) REPORT_ONLY (۴ قاعده)
مهم‌اند ولی برای زنده FP بالا یا ماهیتاً تجمیعی/گذشته‌نگرند؛ پس از تمرین به‌صورت heatmap/timeline/insight:
- **RC-FLU-01 روانی حرکت** — سیگنال تجمیعی کل تلاش؛ ستون فقرات روایت «رشد / بهتر از جلسهٔ قبل». کیوی زنده‌اش وابستگی بازخوردی می‌سازد (guidance hypothesis).
- **RC-KNE-03 heel-hook reach-off** — آسیب در کسری از ثانیه رخ می‌دهد؛ کیوی زنده نمی‌تواند جلویش را بگیرد. در گزارش به‌صورت «لحظهٔ پرریسک + نکتهٔ prehab».
- **RC-KNE-02 drop-knee/high-step عمیق** — اغلب تکنیک عمدی؛ به‌صورت insight بار تجمعی بهتر از قطع زنده.
- **RC-FIN-01 شمارش foot-cut** — پراکسی غیرمستقیم بار انگشت؛ cut عمدی طبیعی است → شمارش پس از جلسه مفید، هشدار زندهٔ «foot-cut!» روی تکنیک خوب شلیک می‌کند.

### ۳) DEFER (۵ قاعده)
نیازمند داده/دوربین بیشتر:
- **RC-KNE-01 valgus** → دوربین frontal ثابت سالن + داده آستانه.
- **RC-HIP-02 وزن روی دست** → نمای جانبی/عمق (دوربین دوم).
- **RC-TRK-01 زاویهٔ تنه** → تخمین زاویهٔ دیواره / baseline per-route.
- **RC-FOOT-02 جذب فرود** → سالن/چنددوربین (سریع و پنهان پشت تشک).
- **RC-SHO-01 shrug غیرفعال** → رست بازوی صاف و shrug شبیه‌اند؛ نیازمند جزئیات کتف/داده بیشتر.

### ۴) REJECT (۳ قاعده)
با دوربین تک‌چشمی و لباس واقعی غیرقابل‌اعتماد، یا ریسک هشدار غلط برای محصول زیاد:
- **RC-FIN-02 full-crimp انگشت** — `not_observable`؛ بدون مدل دست و سنسور نیرو غیرممکن.
- **RC-WRI-01 hyperextension مچ** — مچ بی‌اعتمادترین keypoint هنگام گرفتن؛ محرک‌های TFCC نامرئی.
- **RC-SCA-01 dyskinesis کتف** — متاآنالیز می‌گوید عامل خطر مستقل **نیست**؛ هشدار دادن گمراه‌کننده است.

---

## پنج قاعدهٔ پیشنهادی برای MVP Live Alert

برای هر کدام، چرا برای نسخهٔ اول از نظر **اعتماد کاربر**، **مشاهده‌پذیری با لباس واقعی** و **ریسک false-positive** امن‌تر است:

### ۱. RC-ELB-01 — بازوی خم ایستا (آرنج)
- **چرا امن:** سیگنال درون‌صفحه و قوی head-on؛ لباس medium (آرنج دور از هارنس). FP خام بالا (بازوی خم در پول طبیعی است) اما **گیت حرکت** (آرنج خم *در حالی‌که COM ساکن است* و >۴ ثانیه) آن را به نزدیکِ صفر می‌رساند. لحن ملایم «روی بازوی صاف استراحت کن» → اگر گاهی اشتباه شلیک شود، آسیب اعتماد **پایین** است.
- **کیو فارسی:** «روی بازوی صاف استراحت کن؛ با آرنج خم آویزون نمون.»

### ۲. RC-DWELL-01 — پامپ بدون رست (بار ایستای طولانی)
- **چرا امن:** مقاوم‌ترین به لباس (high)؛ pose قوی. تمایز «رست سالم» (شِیک‌اوت + بازوی صاف) از «استال خستگی» با گیت (سکون طولانی + بدون شِیک‌اوت + بازوی خم) FP را کنترل می‌کند. لحن انگیزشی، نه هشداری → trust **پایین**.
- **کیو فارسی:** «خیلی طولانی موندی؛ اگه رست نمی‌کنی، حرکت بعدی رو برو.»

### ۳. RC-FOOT-01 — جابجایی مکرر پا (پای آرام)
- **چرا امن:** پاها پایدارترین keypoint در سنگ‌نوردی‌اند (دقت >۹۰٪)؛ لباس medium. گیت «≥۳ جابجایی روی یک گیره در <۴s» یک تنظیم عمدی را از فامبل تشخیص می‌دهد. کیوی ملایم تکنیکی → trust **پایین**.
- **کیو فارسی:** «پاها رو آروم و دقیق بذار؛ یه بار، بدون تکرار.»

### ۴. RC-HIP-01 — barn-door کنترل‌نشده
- **چرا امن (مشروط):** تنها خطر سقوط با امضای گسسته و مکانیکی؛ روی چند ثانیه شکل می‌گیرد و قابل‌اصلاح است (می‌توان پا را دوباره درگیر کرد). گیت سخت **flag/dyno** را خارج می‌کند (اندام counter کشیده = flag → سکوت). **اخطار:** لباس low چون هارنس landmark لگن را جابجا می‌کند → LIVE فقط پس از اندازه‌گیری این سوگیری در تست ویدئویی؛ وگرنه تنزل به report.
- **کیو فارسی:** «وزنت داره از روی پاها می‌ره؛ هیپ رو بچرخون به دیوار.»

### ۵. RC-HIP-01b — وزن جداشده از پاها (تعادل)
- **چرا امن (مشروط):** مفهوم «وزن روی پا» قلب تکنیک ایمن است؛ pose قوی، فقط محور افقی تصویر (بدون ادعای عمق). گیت «رشد offset + بدون counter-limb + کاربر ساکن/درگیر». همان اخطار هارنس مثل RC-HIP-01 → مشروط به تست.
- **کیو فارسی:** «وزنت رو ببر روی پاها؛ هیپ رو بچرخون به دیوار.»

> **شفافیت تصمیم:** سه قاعدهٔ اول (آرنج، پامپ، پا) هستهٔ امنِ کانال زنده‌اند — لباس‌مقاوم، trust پایین، گیت‌پذیر. دو قاعدهٔ آخر (هر دو لگن‌محور) بالاترین ارزش ایمنی را دارند اما به سوگیری هارنس حساس‌اند؛ پس **مشروط به اعتبارسنجی تست ویدئویی** LIVE می‌شوند. اگر تست نشان دهد سوگیری هارنس زیاد است، این دو به REPORT_ONLY می‌روند و کانال زنده با سه قاعدهٔ امن آغاز می‌شود. این دقیقاً همان «سکوت بهتر از هشدار غلط» در عمل است.

---

### منابع کلیدی
اصل سکوت/فرکانس: [guidance hypothesis (Winstein & Schmidt)](https://www.tandfonline.com/doi/abs/10.1080/00222890009601379) · [self-controlled feedback meta](https://www.mdpi.com/2076-328x/15/9/1291) · [alarm fatigue review](https://pubmed.ncbi.nlm.nih.gov/24153215/) · [false-alarm vs miss trust asymmetry](https://www.researchgate.net/publication/274976207) · [climbing cognitive load](https://www.sciencedirect.com/science/article/abs/pii/S0003687021000600)
FP/تکنیک مشروع: [straight-arm rest](https://inspirerock.com/climbing-with-straight-arms/) · [flagging](https://www.climbing.com/skills/climbing-techniques-how-to-flag/) · [intentional foot-cuts](https://gripped.com/sections/training/cut-feet-for-stronger-shoulders-and-core/) · [resting on routes](https://www.climbstrong.com/resource-posts/resting-on-routes)
لباس/هارنس: [Theia3D tight vs loose](https://peerj.com/articles/18613/) · [harness fit/iliac crest](https://blog.weighmyrack.com/how-to-fit-a-climbing-harness/)
دوربین/FP: [occlusion benchmark](https://arxiv.org/html/2504.10350v3) · [2D valgus projection limits](https://www.jospt.org/doi/10.2519/jospt.2018.8006) · [scapular dyskinesis not a risk factor](https://pubmed.ncbi.nlm.nih.gov/33211975/)
