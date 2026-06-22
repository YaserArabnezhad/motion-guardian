# Global Injury & Movement Evidence Harvest — Climbing Risk MVP
### سند تصمیم‌ساز پیش از طراحی Rule Engine

> **زبان محصول (ثابت در کل سند):** «تشخیص الگوهای حرکتی پرریسک و کمک به اصلاح حرکت بر اساس شواهد علمی و قواعد بیومکانیکی» — **نه** «تشخیص قطعی آسیب». این محصول جایگزین پزشک/فیزیوتراپیست/مربی نیست. نکتهٔ مهم: مرور سیستماتیک ۲۰۲۴ صریحاً نشان داد شواهد عوامل خطر در سنگ‌نوردی هنوز «قطعی و گاه متناقض» است؛ و taxonomyهای استاندارد (UIAA/IFSC) آسیب را **پس از وقوع** طبقه‌بندی می‌کنند، نه پیش‌بینی از روی postura. بنابراین زبان محافظه‌کارانه نه‌فقط حقوقی بلکه **علمی** درست است.

**تاریخ:** خرداد ۱۴۰۵ / ژوئن ۲۰۲۶
**خروجی همراه:** فایل `Evidence-Harvest-Matrix.xlsx` — ماتریس کامل ۶۲ منبع با ۲۵ ستون درخواستی (source_name تا final_recommendation). این سند، لایهٔ تحلیلی آن ماتریس است.

---

## خلاصهٔ اجرایی

جهان طی دههٔ گذشته **استانداردهای کدگذاری آسیب، نظام‌های نظارت اپیدمیولوژیک و دیتاست‌های حرکتی فراوانی** منتشر کرده — اما این منابع در سه لایهٔ کاملاً مجزا قرار دارند که **هرگز با هم ترکیب نشده‌اند**:

۱. **لایهٔ taxonomy/استاندارد** (OSIICS، IOC، ICD-11، UIAA) — بالغ، باز و آمادهٔ پذیرش. این لایه به شما می‌گوید آسیب‌ها را چطور **کدگذاری و مدل‌سازی** کنید.
۲. **لایهٔ دادهٔ حرکتی** (دیتاست‌های pose/mocap) — فراوان، اما برای سنگ‌نوردی نادر و عمدتاً با **مجوز غیرتجاری**.
۳. **لایهٔ برچسب ریسک** (سالم/پرریسک) — فقط در دادهٔ توان‌بخشی و بیومکانیک اندام تحتانی وجود دارد، **هرگز روی سنگ‌نوردی**.

**نتیجهٔ مرکزی:** هیچ دیتاست عمومی‌ای «حرکت سنگ‌نوردی + برچسب آسیب/ریسک» را با هم ندارد. شکاف داده دقیقاً همین‌جاست. اما — و این مهم است — جهان به شما **سه چیز ارزشمند** می‌دهد که نباید از صفر بسازید: (الف) **مدل دادهٔ آسیب** (OSIICS v16 + IOC 2020 + UIAA Rec.17)، (ب) **پایهٔ علمی قواعد ریسک** (ادبیات بیومکانیک آسیب سنگ‌نوردی)، (پ) **الگوهای روش‌شناختی برچسب‌گذاری کیفیت حرکت** (IntelliRehabDS، UI-PRMD، Fitness-AQA، دیتاست فرود ACL).

بنابراین مسیر درست: **این سه لایه را وارد کنید، و فقط لایهٔ نهایی (برچسب ریسک سنگ‌نوردی روی ویدئوی واقعی) را خودتان بسازید.** این دقیقاً همان moat محصول است.

---

## پاسخ مستقیم به ۹ سؤال کلیدی

**۱. آیا دیتابیس جهانی آماده‌ای وجود دارد که مستقیماً «حرکت پرریسک سنگ‌نوردی» را با ویدئو/pose و برچسب آسیب بدهد؟**
**خیر — قطعاً نه.** دیتاست‌های حرکتی سنگ‌نوردی (CIMI4D، AscendMotion، The Way Up) فقط pose/motion/استفاده از گیره دارند، نه برچسب ریسک. دیتاست‌های دارای برچسب «سالم/پرریسک» (فرود ACL، توان‌بخشی) همگی اندام تحتانی یا حرکات بالینی‌اند، نه سنگ‌نوردی. این دو هرگز با هم وجود ندارند.

**۲. اگر نه، چه منابعی می‌توانند پایهٔ ساخت پایگاه دانش اختصاصی ما باشند؟**
سه دسته: (الف) **استانداردهای کدگذاری**: OSIICS v16، IOC 2020 Consensus، UIAA MedCom Rec.17، ICD-11 — برای schema. (ب) **ادبیات بیومکانیک آسیب سنگ‌نوردی** (Schöffl و همکاران) — برای قواعد و آستانه‌ها. (پ) **الگوهای برچسب‌گذاری کیفیت حرکت**: IntelliRehabDS (CC BY)، UI-PRMD (public domain)، Fitness-AQA و EC3D (taxonomy خطای فرم)، دیتاست فرود ACL ۲۰۲۵ (آستانه‌های کینماتیک ریسک).

**۳. از منابع جهانی چه چیزی باید وارد محصول ما شود؟**
- **مدل داده:** ساختار OSIICS (body region + tissue/pathology + diagnosis) با کدهای ICD-11 معادل.
- **چارچوب دسته‌بندی:** ابعاد IOC 2020 (onset تدریجی/ناگهانی، ناحیهٔ بدن، نوع بافت، شدت، مکانیسم، exposure، burden).
- **شدت مخصوص سنگ‌نوردی:** مقیاس UIAA IIC (۰–۶) و درجه‌بندی پولی Schöffl (I–IV).
- **پایهٔ قواعد:** مکانیسم‌های آسیب مستند (crimp→پولی، dyno/lock-off→شانه، high-step/drop-knee/heel-hook→زانو/همسترینگ).
- **زبان و claimها:** اعداد شیوع از NEISS و IFSC برای استناد، با احتیاط «ریسک» نه «تشخیص».

**۴. از OSIICS / IOC / injury surveillance standards چه چیزی باید در مدل دادهٔ ما بیاید؟**
این مهم‌ترین خروجی عملی است. در دیتابیس، جداول/فیلدهای زیر را بسازید:

| بُعد داده | منبع استاندارد | مقدارها |
|---|---|---|
| `body_region` | OSIICS / IOC | انگشت، مچ، آرنج، شانه، ستون فقرات کمری، زانو، مچ پا… |
| `tissue_pathology` (نوع آسیب) | OSIICS / IOC | پولی/تاندون، لابروم، منیسک، اپیکوندیلیت… |
| `diagnosis_code` | OSIICS v16 | کد + معادل ICD-11 |
| `onset` | IOC 2020 | ناگهانی / تدریجی (overuse) |
| `mechanism` | IOC + ادبیات | crimp، dynamic catch، lock-off، high-step، heel-hook، fall |
| `severity` | UIAA IIC ۰–۶ + Schöffl I–IV | درجهٔ شدت |
| `risk_pattern_id` | **اختصاصی شما** | شناسهٔ الگوی حرکتی پرریسک (لینک به rule engine) |

OSIICS v16 یک فایل XLSX رایگان است (با ذکر منبع، تجاری مجاز) — مستقیماً embed کنید و به ICD-11 map کنید.

**۵. کدام دیتاست‌ها به درد آموزش مدل می‌خورند و کدام‌ها فقط برای استناد علمی؟**
- **آموزش/fine-tune (تجاری مجاز):** The Way Up (تنها ویدئوی سنگ‌نوردی تجاری)، ASPset-510 (CC0)، OpenCap، AddBiomechanics، COCO (pretraining)، IntelliRehabDS + UI-PRMD (classifier کیفیت حرکت).
- **فقط الگوی روش‌شناختی (NC/نامشخص — کد می‌خوانید نه داده):** Fitness-AQA، EC3D، Fit3D، SportsCap، REHAB24-6، دیتاست فرود ACL برای آستانه‌ها.
- **فقط استناد علمی (claim/burden):** NEISS، GBD/IHME، WHO GHO، IFSC surveillance، مرورهای Schöffl.
- **با مجوز قفل (مذاکره لازم):** CIMI4D، AscendMotion — بهترین دادهٔ ۳بعدی سنگ‌نوردی، فقط با لایسنس تجاری از دانشگاه شیامن.

**۶. آیا Google / Google Dataset Search منبع خاصی معرفی می‌کند؟**
Google Dataset Search یک **موتور کشف** است (نه میزبان) و بهترین نقطهٔ ورود واحد، چون همهٔ مخازن را هم‌زمان ایندکس می‌کند و فیلتر «usage rights» برای پیش‌غربال مجوز تجاری دارد. اما API ندارد و پوششش به markup منبع وابسته است. کوئری‌های پیشنهادی: `sport climbing pose dataset`، `climbing motion capture`، `markerless 3D pose dataset CC-BY`، `musculoskeletal injury risk pose video`. **بالاترین بازده برای این محصول از آنِ arXiv/bioRxiv/medRxiv است** (دیتاست‌های سنگ‌نوردی اول آنجا منتشر می‌شوند)، سپس Google Dataset Search، سپس GitHub+Zenodo برای دانلود.

**۷. آیا باید به برخی سازمان‌ها درخواست رسمی data access بدهیم؟**
بله، در صورت نیاز — اما با اولویت‌بندی:
- **ارزش بالا، انجامش بده:** درخواست **لایسنس تجاری CIMI4D / AscendMotion** از دانشگاه شیامن (بهترین دادهٔ ۳بعدی سنگ‌نوردی؛ بزرگ‌ترین قفل قابل بازکردن).
- **ارزش متوسط، فقط اگر برای آموزش مدل لازم شد:** NCAA ISP و High School RIO از طریق Datalys (با IRB + DUA؛ ولی **بدون سنگ‌نوردی**).
- **رد کن:** FITBIR (غیرتجاری + در حالت تعطیلی ۲۰۲۵)، PhysioNet credentialed (غیرتجاری).
- **برای commercial license:** GBD/IHME اگر بخواهی اعداد burden را داخل محصول جا دهی (نه فقط استناد).

**۸. برای سنگ‌نوردی، شکاف داده دقیقاً کجاست؟**
شکاف، **لایهٔ اتصال** است: «ویدئوی واقعی حرکت سنگ‌نوردی» ✕ «برچسب الگوی حرکتی پرریسک توسط مربی + فیزیوتراپیست». هر دو سرِ این رابطه جداگانه وجود دارند (دادهٔ pose سنگ‌نوردی هست؛ روش برچسب‌گذاری ریسک هست) ولی **هیچ‌کس آن‌ها را برای سنگ‌نوردی به هم وصل نکرده**. علاوه بر این، یک شکاف فنی دوم هم هست: **مهم‌ترین محرک آسیب سنگ‌نوردی (نوع گریپ انگشت/crimp) از روی pose بدنِ تک‌دوربین قابل اندازه‌گیری نیست** — این باید صریحاً خارج از دامنهٔ MVP بماند.

**۹. بعد از این harvest، مرحلهٔ بعدی چیست: taxonomy، camera feasibility، یا rule engine؟**
**ترتیب درست: (۱) Taxonomy → (۲) Camera/Pose Feasibility → (۳) Rule Engine.**
ابتدا taxonomy (مدل داده از OSIICS/IOC/UIAA) را قطعی کنید چون ستون فقرات همه‌چیز است و آماده است. سپس یک اسپایک کوتاه **camera feasibility** بزنید تا مشخص شود کدام اندیکاتورهای ریسک واقعاً از pose تک‌دوربین قابل تشخیص‌اند (occlusion دیوار را تست کنید). تنها بعد از آن rule engine را روی اندیکاتورهای **اثبات‌شده قابل‌مشاهده** بسازید — وگرنه قواعدی می‌نویسید که دوربین نمی‌تواند ببیند.

---

## دسته‌بندی منابع (۵ دسته)

### دستهٔ ۱ — منابع پایهٔ علمی و حقوقی محصول
*برای زبان محصول، claimها، طبقه‌بندی آسیب، هشدارها و مستندات.*

**IOC Consensus 2020** (چارچوب روش‌شناسی)، **OSIICS v16** (کد تشخیص، XLSX رایگان، تجاری مجاز با ذکر منبع)، **ICD-11** (لنگرگاه تعامل‌پذیری، CC BY-ND — map کن نه fork)، **UIAA MedCom Rec.17** + **Schöffl Pulley Grading** (شدت مخصوص سنگ‌نوردی)، **NEISS** (شیوع آسیب سنگ‌نوردی آمریکا، عمومی)، **GBD/WHO** (burden، فقط استناد یا با لایسنس). مرورهای Schöffl/Miro و مرور سیستماتیک عوامل خطر برای زبان محافظه‌کارانه.

### دستهٔ ۲ — منابع طراحی taxonomy آسیب و ریسک
*چه آسیب‌هایی، چه نواحی، چه شدت‌ها، چه مکانیسم‌هایی تعریف شوند.*

**OSIICS v16** (ساختار body region + tissue + diagnosis)، **IOC 2020** (ابعاد دسته‌بندی)، **UIAA Rec.17** (IIC severity و کد محل)، **SMDCS** (مرجع متقاطع). دادهٔ شیوع از **NEISS** و **Injury 2022 (bouldering ED)** برای وزن‌دهی به نواحی بدن (مچ پا، انگشت، شانه، آرنج، زانو، کمر).

### دستهٔ ۳ — منابع طراحی Rule Engine
*قواعد حرکتی، شاخص‌های بیومکانیکی، آستانه‌ها، patternها.*

پایهٔ علمی از ادبیات بیومکانیک سنگ‌نوردی: مکانیسم‌های مستند (crimp→پولی، dyno/catch با بازوی کشیده و چرخش خارجی→لابروم شانه، lock-off→بار شانه/آرنج، high-step/drop-knee→منیسک داخلی، heel-hook→همسترینگ/PCL، valgus زانو→ACL). **الگوهای آستانه** از دیتاست فرود **ACL 2025** (زاویهٔ valgus/flexion)، و **taxonomy خطای فرم** از **Fitness-AQA** و **EC3D**. اندیکاتورهای قابل‌مشاهده از pose در جدول زیر.

#### اندیکاتورهای ریسک: چه چیزی از pose تک‌دوربین قابل تشخیص است؟

**✅ قابل تشخیص قوی (هستهٔ MVP):**
کشیدگی/قفل بیش‌ازحد آرنج زیر بار؛ valgus زانو در فرود/high-step؛ فلکشن عمیق زانو در drop-knee؛ پاها در یک طرف مرکز ثقل / وزن روی دست‌ها؛ مکث طولانی (dwell) روی یک اندام؛ روانی مسیر لگن (jerk/entropy پایین = خستگی/ناکارآمدی).

**⚠️ فقط پراکسی (احتیاط — عمق/چرخش/زمان):**
فاصلهٔ لگن از دیوار (نیاز به نمای جانبی/عمق)؛ بالا رفتن/شانه‌بالاانداختن شانه؛ چرخش تنه؛ moment arm پاشنه در heel-hook؛ زاویهٔ lock-off آرنج؛ زاویهٔ بدن نسبت به overhang.

**❌ خارج از دامنه (بزرگ‌ترین محرک آسیب اینجاست):**
نوع گریپ انگشت و مکانیک crimp؛ مقدار نیرو/بار؛ فعال‌سازی عضله و خستگی؛ کینماتیک واقعی کتف. اینها نیاز به ردیابی دست/انگشت، سنسور نیرو یا EMG دارند و در MVP تک‌دوربین قابل‌اتکا نیستند — باید صادقانه خارج بمانند.

#### نمونهٔ ساختار قاعده (declarative، آماده برای پیاده‌سازی)

```
rule: weight_on_arms
  observe: hip_center.x فاصله از midpoint(feet) > آستانه (نسبی)
  context: بازوها در حال تحمل وزن، زاویهٔ بدن عمودی
  risk: افزایش بار اندام فوقانی / overuse
  severity: زرد
  cue (fa): «وزن زیاد روی دست‌ افتاده؛ پا را بیشتر درگیر کن»
  evidence: Daily Climbing COM placement; VDiff footwork
  pose_confidence: high
```

### دستهٔ ۴ — منابع آموزش یا ارزیابی مدل
*ویدئو/pose/mocap/IMU برای benchmark، pretraining، fine-tune، تست.*

**تجاری مجاز و قابل استفادهٔ امروز:** The Way Up (CC BY — تنها ویدئوی سنگ‌نوردی)، ASPset-510 (CC0)، OpenCap (CC BY)، AddBiomechanics (CC BY)، COCO Keypoints (pretraining)، IntelliRehabDS (CC BY) + UI-PRMD (public domain) برای classifier کیفیت حرکت.
**بهترین دادهٔ سنگ‌نوردی ولی قفل‌شده:** CIMI4D، AscendMotion — درخواست لایسنس تجاری.
**موتورهای اجرا/آموزش:** MediaPipe، MoveNet (Apache-2.0)؛ MMPose/RTMPose برای fine-tune؛ YOLO فقط با لایسنس پولی؛ OpenPose حذف.

### دستهٔ ۵ — منابع نامناسب یا کم‌فایده برای MVP
OpenNeuro (دامنهٔ اشتباه)، SoccerNet (NDA + دامنه)، MTL-AQA/AQA-7/FineDiving (فقط score، شیرجه)، Yoga-82 (تصویر ثابت)، FITBIR (غیرتجاری + تعطیل)، PhysioNet credentialed (غیرتجاری)، REHAB24-6 (NC)، Gutenberg Gait (فقط سالم، force-plate).

---

## جمع‌بندی و مرحلهٔ بعد

جهان **مدل داده** و **پایهٔ علمی قواعد** را آماده در اختیار شما گذاشته؛ اما **دادهٔ برچسب‌خوردهٔ ریسک سنگ‌نوردی** را نه — و همین، دارایی دفاع‌پذیر شماست. سه اقدام فوری:

۱. **OSIICS v16 را دانلود و embed کنید** و taxonomy را (با IOC 2020 + UIAA Rec.17) قطعی کنید. این پایهٔ مدل داده است و آماده است.
۲. **یک اسپایک camera/pose feasibility** بزنید: با MediaPipe روی ویدئوی واقعی سنگ‌نوردی تست کنید کدام اندیکاتورهای ستون «✅» واقعاً زیر occlusion دیوار پایدارند.
۳. **درخواست لایسنس تجاری CIMI4D/AscendMotion** را بفرستید (موازی، بدون توقف کار).

سپس rule engine را فقط روی اندیکاتورهای اثبات‌شده بسازید، و از همان ابتدا نرم‌افزار را به ماشین جمع‌آوری دادهٔ برچسب‌خورده تبدیل کنید (مربی + فیزیوتراپیست) — چون این تنها لایه‌ای است که هیچ منبع جهانی نمی‌دهد و هیچ رقیبی نمی‌تواند کپی کند.

---

## منابع کلیدی

**استانداردها:** [OSIICS v16](https://www.johnorchard.com/about-osiics.html) · [IOC Consensus 2020](https://pmc.ncbi.nlm.nih.gov/articles/PMC7029549/) · [ICD-11 API](https://icd.who.int/icdapi) · [UIAA MedCom Rec.17](https://www.theuiaa.org/documents/mountainmedicine/UIAA_MedCom_Rec_No_17_Injury_Classification_2010_V1-4(1).pdf) · [NEISS](https://www.cpsc.gov/cgibin/NEISSQuery/) · [GBD 2023](https://ghdx.healthdata.org/gbd-2023)

**مخازن:** [Google Dataset Search](https://datasetsearch.research.google.com) · [Zenodo](https://zenodo.org) · [Kaggle](https://www.kaggle.com/datasets) · [arXiv](https://arxiv.org)

**دیتاست‌ها:** [ClimbingCap/AscendMotion](https://arxiv.org/abs/2503.21268) · [CIMI4D](https://arxiv.org/abs/2303.17948) · [The Way Up (CC BY)](https://zenodo.org/records/15196867) · [ASPset-510 (CC0)](https://github.com/anibali/aspset-510) · [IntelliRehabDS](https://zenodo.org/records/4610859) · [UI-PRMD](https://webpages.uidaho.edu/ui-prmd/) · [ACL landing 2025](https://www.nature.com/articles/s41597-025-05934-5) · [OpenCap](https://www.opencap.ai/)

**اپیدمیولوژی/بیومکانیک سنگ‌نوردی:** [Miro/Schöffl pulley review](https://journals.sagepub.com/doi/10.1016/j.wem.2021.01.011) · [Bouldering ED injuries (Injury 2022)](https://www.injuryjournal.com/article/S0020-1383(22)00109-7/abstract) · [Overuse risk-factor review](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC10756908/) · [Lock-off shoulder load](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC10623130/) · [Pose for climbing technique (Stanford CS231n)](https://cs231n.stanford.edu/2024/papers/using-pose-estimation-to-analyze-rock-climbing-technique.pdf)
