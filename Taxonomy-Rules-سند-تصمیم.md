# از شواهد جهانی تا محصول: Taxonomy، Rule Engine و اولویت MVP
### سند تصمیم عملیاتی — حرکت‌بان / سنگ‌نوردی

> **قاب زبان محصول (ثابت):** «تشخیص الگوهای حرکتی پرریسک و کمک به اصلاح حرکت بر اساس شواهد علمی و قواعد بیومکانیکی» — نه «تشخیص قطعی آسیب». این موضع نه‌فقط حقوقی، بلکه علمی درست است: مرور سیستماتیک عوامل خطر سنگ‌نوردی شواهد را «قطعی و گاه متناقض» می‌داند، و استانداردهای UIAA/IFSC آسیب را پس از وقوع کد می‌کنند نه پیش‌بینی از روی postura.

این سند سه خروجی عملی می‌دهد و در هر مورد **تصمیم** می‌گیرد، نه توضیح: (۱) Injury/Risk Taxonomy برای مدل داده، (۲) فهرست قواعد قابل‌تبدیل به Rule Engine، (۳) اولویت‌بندی قواعد قابل‌تشخیص با دوربین واقعی برای MVP.
**فایل‌های همراه:** `injury-risk-taxonomy.json` (مدل داده آماده) و `mvp-rules.yaml` (۵ قاعدهٔ MVP به‌صورت declarative).

---

## خلاصهٔ تصمیم (بخوانید قبل از همه)

سه تصمیم تعیین‌کننده که از تلاقی شواهد بیرون آمد:

۱. **پارادوکس مرکزی محصول:** ناحیه‌ای که دوربین بهترین دید را دارد (پایین‌تنه، زاویهٔ تنه، فرود) با مکانیسم‌های **سقوط حاد** هم‌پوشانی دارد؛ اما **پرتکرارترین** آسیب سنگ‌نوردی — پولی انگشت (~۲۷٪ کل آسیب‌ها) — دقیقاً در دستهٔ **غیرقابل‌مشاهده** است. محصول باید صادقانه حول این واقعیت طراحی شود: pose می‌تواند پراکسی بار/postura/سقوط بدهد، اما آسیب شمارهٔ‌یک را مستقیم نمی‌بیند.

۲. **valgus زانو** قوی‌ترین کینماتیک آسیب از نظر علمی است، اما فقط با دوربینی که **دقیقاً در صفحهٔ frontal** باشد معتبر است؛ روی یک دوربین تک که همه‌کار می‌کند، زاویهٔ valgus یک artifact projection است. → از ۵ قاعدهٔ MVP **کنار گذاشته شد**، به فاز دوربین کنترل‌شده موکول شد.

۳. **فاصلهٔ لگن از دیوار / وزن روی دست‌ها** یک کمیت عمقی خالص است و با تک‌دوربین head-on قابل‌اندازه‌گیری نیست؛ فقط نسخهٔ **افقیِ درون‌صفحه‌ای** (barn-door / COM خارج از سطح اتکا) در MVP می‌ماند.

**۵ قاعدهٔ MVP نهایی** (روی تک‌دوربین head-on، لباس و نور واقعی، قابل‌اتکا): بازوی خم مزمن (آرنج)، شانهٔ غیرفعال/shrug، foot-cut (پراکسی بار انگشت) + پای بی‌قرار، مکث طولانی/افت روانی حرکت، و انحراف افقی COM از سطح اتکا (barn-door).

---

## تصمیم به‌ازای هر منبع (۶ پرسش کلیدی)

هر منبع دقیقاً یکی یا چند نقش می‌گیرد. (ماتریس کامل ۶۲ منبع در `Evidence-Harvest-Matrix.xlsx`؛ این‌جا تصمیمِ نقش برای منابع کلیدی این مرحله.)

| منبع | data model? | citation/claims? | training/benchmark? | rule engine? | MVP? | کنار گذاشته شود؟ |
|---|---|---|---|---|---|---|
| **OSIICS v16** | ✅ هستهٔ کدگذاری | ✅ | — | — | ✅ (schema) | خیر — adopt |
| **IOC Consensus 2020** | ✅ ابعاد دسته‌بندی | ✅ | — | — | ✅ (schema) | خیر — adopt |
| **UIAA MedCom Rec.17** | ✅ severity سنگ‌نوردی | ✅ | — | — | ✅ | خیر — adopt |
| **Schöffl Pulley Grade I–IV** | ✅ (severity انگشت) | ✅ | — | △ (فقط انگشت، غیر MVP) | △ | خیر — adopt برای taxonomy |
| **ICD-11** | ✅ (map معادل) | ✅ | — | — | △ | خیر — map نکن fork |
| **NEISS / Injury 2022 / GBD** | △ (وزن نواحی) | ✅ claims شیوع | — | — | △ | خیر — citation |
| **ادبیات بیومکانیک سنگ‌نوردی** (Schöffl/Lutter/Climbing Doctor/Hooper's Beta) | — | ✅ | — | ✅ پایهٔ قواعد | ✅ | خیر — هستهٔ rule engine |
| **بنچمارک دقت pose/occlusion** (Riener 2025، arXiv:2504.10350، ClimbingCap) | — | ✅ (محدودیت) | ✅ | ✅ آستانه/feasibility | ✅ | خیر — مبنای اولویت MVP |
| **The Way Up** (CC BY) | — | — | ✅ تنها ویدئوی سنگ‌نوردی تجاری | △ | ✅ seed | خیر — use |
| **CIMI4D / AscendMotion** | — | — | ✅ بهترین ۳بعدی | — | △ | فقط با لایسنس تجاری (request) |
| **ASPset-510 (CC0) / COCO / OpenCap** | — | — | ✅ pretraining | — | ✅ | خیر — use |
| **IntelliRehabDS / UI-PRMD** | △ (الگوی برچسب) | — | ✅ classifier کیفیت | ✅ الگوی قاعده | △ | خیر — use روش‌شناختی |
| **Fitness-AQA / EC3D** | — | — | △ (NC) | ✅ taxonomy خطای فرم | △ | فقط الگو (NC) |
| **MediaPipe / MoveNet** | — | — | — | ✅ موتور اجرا | ✅ | خیر — use |
| **FITBIR / PhysioNet cred. / REHAB24-6 / OpenNeuro / AQA diving / Yoga-82** | — | — | ✗ | ✗ | ✗ | **بله — reject** (NC/تعطیل/دامنه) |

---

## خروجی ۱ — Injury / Risk Taxonomy (مدل داده)

این taxonomy از OSIICS v16 + IOC 2020 + UIAA Rec.17 مشتق شده و در `injury-risk-taxonomy.json` به‌صورت آماده آمده. ابعاد اصلی مدل داده:

| فیلد | منبع استاندارد | مقادیر شمارشی (enum) |
|---|---|---|
| `body_region` | OSIICS/IOC | finger, hand, wrist, forearm, elbow, shoulder, scapula, lumbar_spine, hip_pelvis, knee, lower_leg, ankle, foot |
| `injury_type` (tissue/pathology) | OSIICS/IOC | pulley_sprain, tendon_strain, ligament_sprain, labral, meniscal, cartilage, muscle_strain, tendinopathy, joint_capsule, fracture, contusion |
| `mechanism` | IOC + ادبیات | crimp_load, dynamic_catch, foot_cut, lock_off, overgrip, high_step, drop_knee, heel_hook, mantle, fall_landing, overuse_cumulative |
| `onset` | IOC 2020 | sudden, gradual_overuse |
| `severity` | UIAA IIC + Schöffl | uiaa_iic: 0–7؛ pulley_grade: I–IV (فقط انگشت) |
| `exposure` | IOC 2020 | session_minutes, climbing_hours, n_attempts (مبنای injuries/1000h) |
| `recurrence` | IOC 2020 | new, recurrent, exacerbation |
| `laterality` | OSIICS | left, right, bilateral, n/a |
| `risk_pattern_id` | **اختصاصی** | لینک به قاعدهٔ rule engine که الگو را علامت زده |
| `pose_confidence` | feasibility | strong, proxy, not_observable |

نکتهٔ کلیدی طراحی: فیلد `risk_pattern_id` (دارایی اختصاصی شما) به taxonomy استاندارد **متصل** می‌شود اما با آن اشتباه نمی‌شود — محصول «الگوی حرکتی پرریسک» را علامت می‌زند، نه «کد آسیب». فیلد `pose_confidence` تضمین می‌کند هیچ قاعده‌ای فراتر از توان واقعی دوربین ادعا نکند.

---

## خروجی ۲ — فهرست قواعد حرکتی (Rule Engine) به تفکیک ناحیه

هر ردیف یک کاندید قاعده با تگ مشاهده‌پذیری از pose تک‌دوربین. (تگ‌ها: 🟢 STRONG درون‌صفحه، 🟡 PROXY نیاز عمق/چرخش، 🔴 NOT-OBSERVABLE.)

| ناحیه | مکانیسم/الگوی پرخطر | سیگنال کینماتیک | تگ | کاندید MVP |
|---|---|---|---|---|
| انگشت/پولی | crimp روی لبهٔ ریز؛ foot-cut هنگام crimp | نوع گریپ/زاویهٔ PIP 🔴؛ **foot-cut** (هر دو پا از دیوار + نوسان COM) 🟢 | mixed | ✅ (فقط پراکسی foot-cut) |
| مچ | hyperextension روی mantle؛ ulnar deviation+pronation (TFCC) | زاویهٔ extension مچ 🟡 (نیاز kpt کف دست)؛ deviation/pronation 🔴 | 🟡/🔴 | defer |
| آرنج | بازوی خم مزمن (brachialis)، overgrip | **زاویهٔ فلکشن آرنج** (شانه-آرنج-مچ)؛ **٪ زمان آرنج <۱۲۰°** 🟢 | 🟢 | ✅ |
| شانه | drop به deadhang غیرفعال؛ reach overhead زیر بار | abduction/elevation 🟡؛ **shrug index** (فاصلهٔ shoulder→ear) 🟢؛ flare آرنج 🟢 | 🟢/🟡 | ✅ |
| کتف | dyskinesis/شانهٔ بالا و غیرفعال | shrug index + عدم‌تقارن ارتفاع شانه 🟡؛ winging واقعی 🔴 | 🟡 | △ (ادغام با شانه) |
| کمر | افت لگن→hyperextension جبرانی؛ چرخش زیر بار | **زاویهٔ تنه نسبت به عمود** 🟢؛ انحنای کمر 🟡؛ چرخش تنه 🟡 | 🟢/🟡 | △ (لین head-on محدود) |
| لگن/COM | وزن پشت پاها؛ barn-door؛ هیپ بسته نشده | فاصلهٔ افقی hip-center از midpoint پاها 🟢 (نسخهٔ افقی)؛ فاصله تا دیوار 🔴 (عمق)؛ چرخش هیپ 🟡 | 🟢/🟡 | ✅ (نسخهٔ افقی/barn-door) |
| زانو | valgus در high-step؛ heel-hook با reach-off؛ drop-knee عمیق | **valgus index** (frontal hip-knee-ankle) 🟢 فقط با دوربین frontal؛ زاویهٔ فلکشن 🟢 درون‌صفحه؛ چرخش 🟡 | 🟢⚠️/🟡 | defer (نیاز دوربین frontal اختصاصی) |
| پا/footwork | placement شلخته؛ وزن روی دست؛ فرود سفت/چرخشی | **jitter/سرعت kpt مچ‌پا** (پای بی‌قرار) 🟢؛ شمارش reposition 🟢؛ inversion فرود 🟡 | 🟢 | ✅ |

---

## خروجی ۳ — اولویت‌بندی MVP

### D. قواعدی که علمی مهم‌اند اما با دوربین معمولی قابل تشخیص نیستند → **وارد هشدار زندهٔ MVP نشوند**

این‌ها حتی اگر پزشکی مهم باشند، نباید ادعای feedback روی‌شان شود (چون دوربین نمی‌بیند → هشدار کاذب و بی‌اعتمادی):

- **نوع گریپ انگشت / مکانیک crimp / بار پولی / نیروی گرفتن** — آسیب شمارهٔ‌یک سنگ‌نوردی، اما بدون مدل دست و سنسور نیرو غیرممکن. (فقط پراکسی غیرمستقیم foot-cut مجاز.)
- **انحراف ulnar/radial و pronation مچ** — محرک‌های واقعی TFCC، خارج از دید.
- **چرخش داخلی/خارجی شانه و هیپ، فاصلهٔ واقعی reach، فاصلهٔ لگن تا دیوار** — کمیت‌های عمقی/خارج‌صفحه؛ روی تک‌دوربین artifact.
- **winging واقعی کتف** — هیچ keypoint کتف وجود ندارد.
- **valgus زانو با زاویهٔ عددی دقیق** — فقط با دوربین دقیقاً frontal معتبر؛ روی دوربین چندکاره قابل ادعا نیست.

### E. قواعدی که علمی مهم‌اند و با دوربین و لباس واقعی احتمالاً قابل تشخیص‌اند → **کاندید MVP**

تأییدشده توسط بنچمارک‌های دقت pose (سیگنال‌های درون‌صفحه با دوربین درست‌جهت‌گرفته):

- **زاویهٔ فلکشن آرنج و ٪ زمان بازوی خم** (head-on) — 🟢.
- **shrug index و عدم‌تقارن شانه** (head-on) — 🟢.
- **مکث/dwell و روانی مسیر لگن (jerk/entropy)** — 🟢، مستقل از زاویه.
- **jitter مچ‌پا / پای بی‌قرار و شمارش reposition** — 🟢، پاها در سنگ‌نوردی پایدارترین keypointها هستند.
- **انحراف افقی COM از سطح اتکا (barn-door)** — 🟢 در نسخهٔ درون‌صفحه.
- **foot-cut** به‌عنوان پراکسی جهش بار انگشت — 🟢.
- **زاویهٔ تنه نسبت به عمود** (کمر) — 🟢 ولی head-on محدود؛ کاندید فاز بعد.

> **شرط feasibility مشترک همهٔ قواعد:** آستانهٔ visibility هر landmark لازم ≥ ۰٫۶–۰٫۷؛ نیاز به ۵–۱۰ فریم متوالی (debounce در ۳۰fps ≈ ۰٫۲–۰٫۳ ثانیه) قبل از شلیک هشدار؛ اگر هر landmark لازم وسط پنجره افت کرد، شمارنده ریست شود (نه درون‌یابی). دوربین: head-on، سه‌پایه، ~۳–۵ متر، قاب کامل بدن با فضای بالای سر.

---

## A. استانداردهایی که باید در data model adopt شوند

| بُعد | استاندارد adopt‌شده | اقدام |
|---|---|---|
| `body_region`, `injury_type` | **OSIICS v16** (XLSX رایگان، تجاری مجاز با ذکر منبع) | دانلود، embed، map به ICD-11 |
| ابعاد دسته‌بندی (onset, mechanism, exposure, recurrence, severity, burden) | **IOC Consensus 2020 (STROBE-SIIS)** | mirror ابعاد در schema |
| `severity` سنگ‌نوردی | **UIAA MedCom Rec.17 (IIC 0–7)** + **Schöffl Pulley I–IV** | enum شدت |
| تعامل‌پذیری/کد خارجی | **ICD-11** (CC BY-ND) | map معادل، fork نکن |
| مرجع متقاطع | SMDCS | اختیاری |

## B. منابعی برای product claims و زبان حقوقی محافظه‌کارانه

- **مرور سیستماتیک عوامل خطر overuse (PMC10756908):** صریحاً شواهد را غیرقطعی می‌داند → پشتوانهٔ مستقیم زبان «الگوی پرریسک» نه «تشخیص».
- **UIAA Rec.17 / IFSC surveillance:** نشان می‌دهد استانداردها آسیب را پس از وقوع کد می‌کنند، نه پیش‌بینی → محصول «پایش ریسک» است نه «پیش‌بینی آسیب».
- **NEISS + Injury 2022 (bouldering ED) + GBD:** اعداد شیوع برای ادعای «چرا این مهم است»، با احتیاط استناد (نه claim داخل محصول مگر لایسنس).
- **بنچمارک دقت pose (Riener 2025، arXiv:2504.10350):** پشتوانهٔ صداقت فنی — محصول فقط روی سیگنال‌های اثبات‌شده هشدار می‌دهد.

## C. منابع پایگاه دانش سنگ‌نوردی به تفکیک ۹ ناحیه

| ناحیه | منبع کلیدی |
|---|---|
| finger/pulley | Schöffl/Miro (PubMed 33966972)، Climbing Doctor pulley، PIP-angle study (PMC11048272) |
| wrist | Schöffl 2023 AJSM، Climbing Doctor TFCC، Hooper's Beta TFCC |
| elbow | trainingforclimbing (medial epicondylitis)، Springer elbow chapter، Climbing Doctor biceps |
| shoulder | Hooper's Beta SIS، Climbing Doctor SLAP/instability |
| scapula | scapular dyskinesis prevalence (PMC4765819)، Climbing Doctor scapular، Hooper's Beta dyskinesis |
| lumbar spine | Frontiers youth LBP (74.4%)، Climbing Doctor LBP/overhang core |
| hip/COM | Climbing.com hips، Boulderflash positioning، Schöffl/Ehiogu hamstring |
| knee | Lutter/Popp/Schöffl (PMC5954325)، Climbing Doctor heel-hook، Hooper's Beta lateral knee |
| foot placement | Frontiers "Art of Falling" (PMC12312403)، Climbing Doctor landing، Climbing.com footwork |

---

## F. پنج قاعدهٔ پیشنهادی MVP

نسخهٔ ماشینی declarative در `mvp-rules.yaml`. خلاصهٔ تصمیم‌محور:

### قاعدهٔ ۱ — بازوی خم مزمن (آرنج)
- **body_region:** elbow (+ پیامد شانه)
- **risk mechanism:** overuse brachialis در بازوی پیوسته خم + pronate؛ نبود استراحت روی بازوی صاف
- **observable indicator:** ٪ زمان climb با زاویهٔ آرنج < ۱۲۰° بالاتر از آستانه؛ dwell پیوسته < ۱۰۰°
- **landmarks:** shoulder(11/12)، elbow(13/14)، wrist(15/16)
- **confidence:** visibility ≥ ۰٫۶ هر سه؛ ≥ ۸ فریم متوالی
- **visual overlay:** هالهٔ زرد روی آرنج + آیکون «بازوی صاف»
- **audio (fa):** «روی بازوی صاف استراحت کن؛ از آویزان موندن با آرنج خم پرهیز کن»
- **evidence:** trainingforclimbing؛ Springer elbow chapter
- **reason for MVP:** زاویهٔ آرنج درون‌صفحه head-on قوی و کم‌خطا؛ آسیب overuse شایع و قابل‌اصلاح

### قاعدهٔ ۲ — شانهٔ غیرفعال / shrug
- **body_region:** shoulder + scapula
- **risk mechanism:** افت به deadhang غیرفعال با شانهٔ بالا → تنگی subacromial؛ نبود set کتف
- **observable indicator:** shrug index (فاصلهٔ عمودی shoulder→ear نرمال‌شده با طول تنه) زیر آستانه (شانه نزدیک گوش)؛ رویداد افت = elevation + سرعت رو‌به‌پایین COM با آرنج کشیده
- **landmarks:** shoulder(11/12)، ear(7/8)، hip(23/24) برای نرمال‌سازی
- **confidence:** visibility ≥ ۰٫۶؛ ≥ ۸ فریم
- **visual overlay:** فلش «شانه پایین و عقب» + هالهٔ زرد روی شانه
- **audio (fa):** «شانه‌ت رو فعال کن؛ پایین و عقب، آویزون نمون»
- **evidence:** Hooper's Beta SIS؛ Climbing Doctor scapular
- **reason for MVP:** head-on قوی؛ شانه دومین ناحیهٔ overuse؛ cue ساده

### قاعدهٔ ۳ — foot-cut + پای بی‌قرار (پراکسی بار انگشت و کنترل)
- **body_region:** foot/ankle (+ پراکسی finger-load)
- **risk mechanism:** کنده‌شدن ناگهانی هر دو پا روی crimp = جهش بار اکسنتریک انگشت؛ placement شلخته = overload اندام فوقانی
- **observable indicator:** هر دو ankle/toe از ناحیهٔ اتکا جدا + نوسان جانبی COM (foot-cut)؛ jitter/سرعت بالای kpt مچ‌پا و شمارش reposition (پای بی‌قرار)
- **landmarks:** ankle(27/28)، foot_index(31/32)، hip-center mid(23,24)
- **confidence:** visibility ≥ ۰٫۷ (پاها پایدارترین)؛ رویداد foot-cut تک‌فریم اما تأییدشده با نوسان COM
- **visual overlay:** فلاش روی پاها هنگام cut + شمارندهٔ «پای آرام»
- **audio (fa):** «پاها رو آروم بذار، نه با ضربه؛ پاها رو درگیر نگه دار»
- **evidence:** The Way Up (دقت پا >۹۰٪)؛ Climbing Doctor؛ Frontiers Art of Falling
- **reason for MVP:** پاها در سنگ‌نوردی قابل‌اتکاترین keypointها؛ تنها پل اخلاقی به ریسک انگشت بدون ادعای دیدن انگشت

### قاعدهٔ ۴ — مکث طولانی / افت روانی حرکت (خستگی و بار ایستا)
- **body_region:** general / forearm overuse proxy
- **risk mechanism:** بار ایزومتریک طولانی و حرکت ناکارآمد (jerk بالا) = خستگی و افزایش ریسک
- **observable indicator:** dwell طولانی روی یک اندام (جابجایی کم بین‌فریمی)؛ افت روانی مسیر لگن (jerk/entropy بالا) نسبت به baseline خود کاربر
- **landmarks:** hip-center mid(23,24) + ردیابی کلی
- **confidence:** مستقل از زاویه؛ پنجرهٔ زمانی چندثانیه‌ای
- **visual overlay:** نوار «روانی حرکت» + نشانگر مکث
- **audio (fa):** «خیلی طولانی موندی؛ یه موقعیت استراحت پیدا کن» / «روان‌تر حرکت کن»
- **evidence:** Sibella (jerk fluency)؛ MDPI Sensors؛ CS231n
- **reason for MVP:** view-agnostic و robust؛ معیار «رشد» و «بهتر از جلسهٔ قبل» را مستقیم تغذیه می‌کند

### قاعدهٔ ۵ — انحراف افقی COM از سطح اتکا (barn-door / تعادل)
- **body_region:** hip/COM
- **risk mechanism:** COM خارج از سطح اتکای پاها → گشتاور چرخشی (barn-door)، overload و بی‌تعادلی
- **observable indicator:** فاصلهٔ افقی hip-center از midpoint پاها فراتر از آستانه (نسخهٔ درون‌صفحه)؛ چرخش خط شانه-لگن از صفحهٔ دیوار
- **landmarks:** hip(23/24)، ankle(27/28)، shoulder(11/12)
- **confidence:** visibility ≥ ۰٫۶؛ ≥ ۸ فریم؛ **فقط محور افقی تصویر** (عمق ادعا نشود)
- **visual overlay:** خط شاقول از COM + ناحیهٔ سبز سطح اتکا
- **audio (fa):** «وزنت رو ببر روی پاها؛ هیپ رو بچرخون به دیوار»
- **evidence:** Climbing.com hips؛ Boulderflash positioning
- **reason for MVP:** geometry اسکلتی head-on قوی؛ مفهوم «وزن روی پا» قلب تکنیک ایمن؛ صریحاً نسخهٔ افقی (نه عمقی) تا ادعای فراتر از توان نشود

---

## جمع‌بندی و مرحلهٔ بعد

تصمیم نهایی این مرحله: **taxonomy را از OSIICS/IOC/UIAA قطعی کن، rule engine را فقط روی ۵ قاعدهٔ بخش F بساز، و هر چیز بخش D را صریحاً خارج از ادعای زنده بگذار.** والگوس زانو و فاصلهٔ لگن-دیوار را به فاز «دوربین دوم / side-view» موکول کن — همان ارتقایی که با افزودن یک گوشی جانبی، بیشترین ارزش را باز می‌کند.

مرحلهٔ بعد به‌ترتیب: (۱) embed فایل `injury-risk-taxonomy.json` در مدل دادهٔ بک‌اند؛ (۲) پیاده‌سازی `mvp-rules.yaml` در ماژول مشترک rule-engine؛ (۳) اسپایک کالیبراسیون آستانه‌ها با ویدئوی واقعی + تأیید مربی برای کاهش خطای کاذب. از همان ابتدا، هر جلسه را به دادهٔ برچسب‌خوردهٔ بالقوه (با رضایت) تبدیل کن.

---

### منابع کلیدی
استانداردها: [OSIICS v16](https://www.johnorchard.com/about-osiics.html) · [IOC 2020](https://pmc.ncbi.nlm.nih.gov/articles/PMC7029549/) · [UIAA Rec.17](https://journals.sagepub.com/doi/full/10.1016/j.wem.2010.11.008) · [Schöffl Pulley Grade](https://journals.sagepub.com/doi/full/10.1580/1080-6032(2003)014%5B0094:PIIRC%5D2.0.CO;2)
بیومکانیک: [knee/heel-hook PMC5954325](https://pmc.ncbi.nlm.nih.gov/articles/PMC5954325/) · [Climbing Doctor](https://theclimbingdoctor.com/) · [Hooper's Beta](https://www.hoopersbeta.com/) · [youth LBP](https://www.frontiersin.org/journals/sports-and-active-living/articles/10.3389/fspor.2023.1328811/full)
feasibility pose: [MediaPipe Pose](https://ai.google.dev/edge/mediapipe/solutions/vision/pose_landmarker) · [occlusion benchmark](https://arxiv.org/html/2504.10350v2) · [monocular angle accuracy (Riener 2025)](https://www.nature.com/articles/s41598-025-22626-7) · [ClimbingCap](https://arxiv.org/abs/2503.21268) · [The Way Up](https://arxiv.org/abs/2505.12854) · [CS231n climbing pose](https://cs231n.stanford.edu/2024/papers/using-pose-estimation-to-analyze-rock-climbing-technique.pdf)
