# Climbing MVP Rule Candidate Register — Evidence × Camera Feasibility
### سند تصمیم واحد (ادغام بیومکانیک + قابلیت تشخیص دوربینی)

> **زبان محصول (ثابت):** «الگوی حرکتی پرریسک» / «افزایش ریسک فشار» / «نیازمند اصلاح حرکت» — هرگز «تشخیص قطعی آسیب» یا «این حرکت باعث آسیب می‌شود».

این سند دو خط تحقیق (شواهد بیومکانیک آسیب سنگ‌نوردی، و قابلیت تشخیص واقعی با دوربین تک‌چشمی و لباس واقعی) را در **یک register تصمیم‌محور** ادغام می‌کند. هدف: تصمیم دقیق دربارهٔ اینکه هر قاعده وارد کدام فاز شود.
**فایل همراه:** `Rule-Candidate-Register.xlsx` — register کامل ۱۶ کاندید با تمام ۲۱ ستون درخواستی.

---

## یافتهٔ مرکزی (بخوانید قبل از همه)

پس از ادغام شواهد، یک واقعیت سخت روشن شد: **با معیار سخت‌گیرانهٔ MVP_live، تقریباً هیچ قاعده‌ای امروز واجد شرایط هشدار زنده نیست.** گلوگاه، `false_positive_risk` است.

دلیل ساختاری: دوربین **هندسه** را می‌بیند، نه **قصد** را. تکنیک سالم سنگ‌نوردی پر از حرکاتی است که از نظر بصری دقیقاً شبیه «الگوی بد» هستند:

- بازوی خم در یک **پول فعال** طبیعی است، نه overuse.
- **رست روی بازوی صاف** (مهم‌ترین تکنیک ذخیرهٔ انرژی) از نظر بصری شبیه shrug غیرفعال است.
- **foot-cut عمدی** (در dyno و حرکات دینامیک) تکنیک استاندارد است، نه ریسک.
- **مکث برای رست/شِیک‌اوت** سالم است و عیناً شبیه «استال خستگی» دیده می‌شود.
- **flag عمدی** عمداً COM را از سطح اتکا خارج می‌کند.

هشدار زندهٔ کاذب = از دست رفتن اعتماد ورزشکار. پس هشدار زنده باید **نزدیک به صفر false-positive** باشد، و این یعنی فقط سیگنال‌هایی که از context-gating + debounce + baseline سالم بیرون می‌آیند مجازند.

دو محدودیت سخت‌افزاری مکمل:
1. **هارنس دقیقاً روی landmark لگن (۲۳/۲۴) می‌نشیند** و آن را به‌طور سیستماتیک جابجا می‌کند → سیگنال‌های COM/هیپ/تنه `clothing_robustness = low`. این سوگیری اندازه‌گیری‌نشده است و باید پایلوت شود.
2. **عمق در تک‌دوربین وجود ندارد** → فاصلهٔ لگن تا دیوار و valgus زانو (در نمای غیر-frontal) artifact می‌شوند.

**نتیجه:** قوی‌ترین کاندید زنده، barn-door کنترل‌نشده است — و حتی آن هم تا اعتبارسنجی روی فوتیج واقعی (به‌خاطر سوگیری هارنس) فقط «pending validation» است.

---

## متدولوژی تصمیم: دروازهٔ سخت‌گیرانهٔ MVP_live

یک قاعده فقط وقتی `MVP_live` می‌شود که **همهٔ** شش شرط برقرار باشد:

۱. `scientific_evidence_strength` ≥ medium
۲. `pose_observability` = strong
۳. `clothing_robustness` ≥ medium
۴. `false_positive_risk` ≠ high
۵. هشدار اصلاحی واضح و ساده داشته باشد
۶. با یک دوربین موبایل یا یک دوربین ثابت سالن قابل اجرا باشد

اگر شواهد قوی ولی `pose_observability = proxy_only` → `MVP_report_only` یا `Phase_2` (نه زنده).
اگر نیازمند hand/finger force، EMG، force plate، IMU، multi-camera یا دوربین نزدیک → از MVP_live رد، به `Phase_2` یا `Research_only`.

---

## Register فشرده (نمای تصمیم)

ستون‌های کامل در فایل Excel؛ این‌جا ستون‌های تصمیم‌ساز.

| id | ناحیه | الگوی پرریسک | شواهد | pose | لباس | FP | فاز |
|---|---|---|---|---|---|---|---|
| RC-HIP-01 | لگن | barn-door کنترل‌نشده | medium | strong | **low** | medium | **MVP_live (مشروط)** |
| RC-KNE-03 | زانو | heel-hook reach-off | high | proxy | medium | medium | MVP_report_only |
| RC-KNE-02 | زانو | drop-knee/high-step عمیق | high | strong | medium | medium | MVP_report_only |
| RC-ELB-01 | آرنج | بازوی خم ایستا (overuse) | medium | strong | medium | **high** | MVP_report_only |
| RC-FIN-01 | انگشت | foot-cut (پراکسی بار انگشت) | high | proxy | medium | **high** | MVP_report_only |
| RC-DWELL-01 | ساعد | مکث طولانی vs رست | medium | strong | high | **high** | MVP_report_only |
| RC-FLU-01 | عمومی | افت روانی حرکت | medium | strong | high | medium | MVP_report_only |
| RC-FOOT-01 | پا | پای بی‌قرار/footwork | medium | strong | medium | medium | MVP_report_only |
| RC-HIP-02 | لگن | وزن روی دست (لگن دور از دیوار) | medium | proxy | low | high | Phase_2 (side cam) |
| RC-KNE-01 | زانو | valgus زانو | high | proxy | low | high | Phase_2 (frontal cam) |
| RC-TRK-01 | کمر | over-extension تنه | medium | proxy | medium | high | Phase_2 (wall-angle) |
| RC-SHO-01 | شانه | shrug غیرفعال | medium | proxy | high | high | Phase_2 |
| RC-FOOT-02 | مچ پا | فرود سفت/چرخشی | high | proxy | low | high | Phase_2 (hall) |
| RC-WRI-01 | مچ | hyperextension مچ (مانتل) | low | proxy | low | high | Research_only |
| RC-FIN-02 | انگشت | full-crimp روی لبه ریز | high | **not_observable** | low | high | Research_only |
| RC-SCA-01 | کتف | dyskinesis کتف | low | proxy | high | high | **Reject** |

---

## خروجی‌های اجباری: شش لیست تصمیم

### ۱) پنج قاعدهٔ پیشنهادی برای MVP_live
> **هشدار صداقت:** با دروازهٔ سخت‌گیرانه، فقط **RC-HIP-01** همهٔ شروط را (به‌جز clothing که به‌خاطر هارنس low است) نزدیک می‌کند. بنابراین این پنج‌تا «**کاندیدهای زنده برای اعتبارسنجی در تست ویدئویی**» هستند، نه پنج قاعده‌ای که همین فردا live شوند. تست ویدئویی تعیین می‌کند کدام‌ها واقعاً به live ارتقا یابند؛ بقیه به report-only تنزل می‌کنند.

1. **RC-HIP-01 — barn-door کنترل‌نشده** (قوی‌ترین). امضای گسسته و مکانیکی دارد (چرخش تنه از دیوار + رشد offset + نبود اندام counter). تنها خطر سقوط با سیگنال لحظه‌ای. *مشروط به اندازه‌گیری سوگیری هارنس.*
2. **RC-KNE-03 — heel-hook reach-off**. مکانیسم peer-reviewed (Lutter/Popp/Schöffl)؛ رویداد گسسته (پاشنه بالای لگن + کشش ناگهانی دست). نیاز به گیت controlled-vs-uncontrolled.
3. **RC-KNE-02 — drop-knee/high-step عمیق**. فلکشن درون‌صفحه قابل‌مشاهده؛ مکانیسم منیسک peer-reviewed. گیت «زیر بار + عمق فراتر از آستانه».
4. **RC-HIP-01b — انحراف جانبی COM از سطح اتکا** (نسخهٔ افقیِ زیرمجموعهٔ barn-door). فقط محور افقی تصویر؛ صریحاً بدون ادعای عمق.
5. **RC-ELB-01 — بازوی خم ایستا** فقط با گیت حرکت (آرنج خم **در حالی‌که COM ساکن است**). بدون گیت حرکت، FP بالا → اگر تست ویدئویی گیت را تأیید نکرد، به report-only برود.

### ۲) قواعد مناسب MVP_report_only (در گزارش پس از جلسه، نه زنده)
- **RC-FLU-01** افت روانی حرکت (jerk/entropy) — مقاوم‌ترین به لباس؛ ستون فقرات روایت «رشد / بهتر از جلسهٔ قبل».
- **RC-DWELL-01** مکث طولانی vs استال — تحلیل pacing، با تمایز «رست سالم» (شِیک‌اوت + بازوی صاف) از «استال خستگی».
- **RC-ELB-01** درصد زمان بازوی خم ایستا.
- **RC-FIN-01** شمارش و بزرگیِ foot-cut (به‌عنوان رویداد، نه هشدار ریسک).
- **RC-FOOT-01** امتیاز «پای آرام» و شمارش reposition.
- **RC-KNE-02 / RC-KNE-03** زمینهٔ heel-hook و drop-knee عمیق (تا اعتبارسنجی زنده).

### ۳) قواعد مهم اما نیازمند داده/تحقیق بیشتر
- **RC-KNE-01 valgus زانو** — قوی‌ترین کینماتیک آسیب علمی، اما نیازمند دوربین دقیقاً frontal (سالن) + داده برای آستانه؛ روی تک‌دوربین چندکاره artifact.
- **RC-TRK-01 over-extension تنه** — نیازمند تخمین زاویهٔ دیواره (overhang مشروع شبیه over-extension است) و baseline per-route.
- **RC-HIP-02 وزن روی دست** — نیازمند نمای جانبی/عمق.
- **RC-FIN-01 پراکسی بار انگشت** — نیازمند داده برای تمایز foot-cut کنترل‌شده از کنترل‌نشده.

### ۴) قواعد غیرقابل‌اعتماد با دوربین تک‌چشمی و لباس واقعی
- **RC-FIN-02 full-crimp / بار پولی** — `not_observable`؛ بدون مدل دست و سنسور نیرو غیرممکن (آسیب شمارهٔ‌یک، اما خارج از دید).
- **RC-WRI-01 hyperextension مچ (TFCC)** — مچ بی‌اعتمادترین keypoint هنگام گرفتن؛ محرک‌های واقعی (deviation/pronation) نامرئی.
- **RC-SHO-01 shrug غیرفعال** — رست بازوی صاف (تکنیک خوب) و lock-off دقیقاً شبیه آن دیده می‌شوند؛ FP بالا.
- **RC-KNE-01 valgus** روی دوربین غیر-frontal — artifact projection.
- **RC-HIP-02 فاصلهٔ لگن-دیوار** — کمیت عمقی خالص.

### ۵) قواعدی که برای فاز سالن/چنددوربینه مناسب‌ترند
- **RC-KNE-01 valgus زانو** — دوربین ثابت frontal سالن، گیت frontal.
- **RC-FOOT-02 جذب فرود / inversion مچ پا** — سریع و نزدیک زمین و پنهان پشت تشک؛ چنددوربین/سالن.
- **RC-HIP-02 وزن روی دست** + **RC-TRK-01 زاویهٔ تنه** — با دوربین جانبی دوم (بزرگ‌ترین ارتقای ارزش).
- هر تحلیل دقیق ۳بعدی زاویهٔ مفصل — multi-camera سالن.

### ۶) قواعدی که باید از همین حالا برایشان داده واقعی ضبط و برچسب‌گذاری شود
`data_collection_priority = high`:
- **RC-HIP-01 barn-door** — برای کالیبراسیون گیت flag-vs-barn-door و اندازه‌گیری سوگیری هارنس روی لگن.
- **RC-KNE-03 heel-hook** و **RC-FIN-01 foot-cut** — برای تمایز کنترل‌شده/کنترل‌نشده (هستهٔ کاهش FP).
- **RC-FLU-01 روانی حرکت** — برای ساختن baseline فردی و روایت رشد.
- **RC-FOOT-01 footwork** — برچسب «پای آرام» مربی.
این دقیقاً همان دادهٔ برچسب‌خورده‌ای است که moat محصول را می‌سازد و هیچ منبع جهانی‌ای نمی‌دهد.

---

## تصمیم نهایی: Rule Engine Contract یا تست ویدئویی؟

**تصمیم روشن: هنوز وارد Rule Engine Contract نشوید. ابتدا یک تست ویدئویی کوچک با ورزشکار پوشیده روی دیوارهٔ واقعی لازم است.**

دلیل، مستقیماً از یافته‌های همین سند:

۱. **سوگیری هارنس روی landmark لگن اندازه‌گیری‌نشده است** و قلب سیگنال‌های COM/هیپ/تنه (از جمله قوی‌ترین کاندید زندهٔ ما، barn-door) را تهدید می‌کند. این را باید قبل از قرارداد کمّی کرد.

۲. **نرخ واقعی false-positive** هر کاندید در برابر تکنیک عمدی (flag، رست بازوی صاف، foot-cut کنترل‌شده، dyno) هنوز روی فوتیج واقعی سنجیده نشده. Rule Engine Contract بدون این اعداد، آستانه‌ها را روی حدس بنا می‌کند.

۳. **بقای سیگنال‌ها در شرایط واقعی** (لباس گشاد، پودر، نور سالن، occlusion دیوار) باید تأیید شود — به‌ویژه اینکه «پاها پایدارترین keypoint هستند» را روی دیوارهٔ واقعی خودتان وارسی کنید.

### مشخصات تست ویدئویی پیشنهادی (سبک، ۱–۲ هفته)
- **سوژه:** ۳–۵ سنگ‌نورد با سطوح مختلف، با لباس و هارنس واقعی، روی دیوارهٔ واقعی (عمودی + کمی overhang).
- **دوربین:** یک گوشی head-on (سه‌پایه، ۳–۵ متر) + در صورت امکان یک گوشی جانبی برای مقایسه.
- **اجرا:** MediaPipe Pose روی فوتیج؛ محاسبهٔ landmarkها و سیگنال‌های ۸ کاندید برتر.
- **سنجه‌ها:** (الف) سوگیری/پراکندگی landmark لگن با و بدون هارنس؛ (ب) نرخ false-positive هر سیگنال در برابر کلیپ‌های تکنیک عمدی (flag/رست/foot-cut کنترل‌شده) که مربی برچسب «سالم» زده؛ (پ) نرخ dropout و میانگین confidence در شرایط نور/لباس واقعی.
- **خروجی:** جدول «کدام سیگنال نزدیک‌صفر FP است» → فقط همان‌ها وارد MVP_live می‌شوند؛ بقیه report-only.

**بعد از این تست،** با اعداد واقعی FP و سوگیری، وارد **Rule Engine Contract** می‌شوید و آستانه‌ها/گیت‌ها را روی داده بنا می‌کنید، نه حدس. فایل‌های `injury-risk-taxonomy.json` و `mvp-rules.yaml` که قبلاً ساخته شد، نقطهٔ شروع آمادهٔ این قرارداد هستند — فقط آستانه‌هایشان منتظر دادهٔ این تست‌اند.

---

### منابع کلیدی
شواهد بیومکانیک: [finger pulley WEM 2021](https://pubmed.ncbi.nlm.nih.gov/33966972/) · [knee mechanisms AJSM 2020](https://journals.sagepub.com/doi/abs/10.1177/0363546519899931) · [heel-hook WEM 2016](https://www.sciencedirect.com/science/article/abs/pii/S1080603215004676) · [scapular dyskinesis meta (NOT a risk factor)](https://pubmed.ncbi.nlm.nih.gov/33211975/) · [Art of Falling 2025](https://www.frontiersin.org/journals/sports-and-active-living/articles/10.3389/fspor.2025.1609133/full)
قابلیت تشخیص/FP: [occlusion benchmark](https://arxiv.org/html/2504.10350v3) · [The Way Up](https://arxiv.org/abs/2505.12854) · [PoseBench corruptions](https://arxiv.org/html/2406.14367v1) · [2D valgus projection limits (JOSPT)](https://www.jospt.org/doi/10.2519/jospt.2018.8006) · [BlazePose presence/confidence](https://research.google/blog/on-device-real-time-body-pose-tracking-with-mediapipe-blazepose/)
لباس/هارنس: [Theia3D tight vs loose (PeerJ 2025)](https://peerj.com/articles/18613/) · [loose-clothing ground truth](https://arxiv.org/abs/2212.04820) · [harness fit / iliac crest](https://blog.weighmyrack.com/how-to-fit-a-climbing-harness/)
تکنیک (تمایز قصد از شکست): [straight-arm rest](https://inspirerock.com/climbing-with-straight-arms/) · [flagging](https://www.climbing.com/skills/climbing-techniques-how-to-flag/) · [intentional foot-cuts](https://gripped.com/sections/training/cut-feet-for-stronger-shoulders-and-core/) · [resting on routes](https://www.climbstrong.com/resource-posts/resting-on-routes)
