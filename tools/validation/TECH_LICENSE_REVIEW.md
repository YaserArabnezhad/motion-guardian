# بررسی لایسنس تکنولوژی‌های تشخیص بدن
### برای ابزار validation — فقط گزینه‌های رایگان / open-source / محلی

> **اصل انتخاب:** فقط تکنولوژی‌هایی مجازند که رایگان، open-source، خوداجرا (self-hosted) و بدون وابستگی به API پولی، سرور خارجی یا vendor lock-in باشند. هر گزینهٔ مبهم/غیرتجاری/AGPL/پژوهشی-only نصب نمی‌شود مگر فقط برای مطالعهٔ جداگانه.
>
> **اصل حاکم محصول:** در هشدار زنده، سکوت بهتر از هشدار غلط است.

## جدول خلاصه

| تکنولوژی | رایگان | open-source | لایسنس | استفادهٔ تجاری | نیاز به سرور خارجی | وضعیت در این مرحله |
|---|---|---|---|---|---|---|
| **MediaPipe Pose (solutions, legacy)** | ✅ | ✅ | Apache-2.0 | ✅ مجاز | ❌ خیر (روی دستگاه) | **نصب‌شده — backend پیش‌فرض فعلی** |
| **MediaPipe Pose Landmarker (Tasks API)** | ✅ | ✅ | Apache-2.0 | ✅ مجاز | ❌ خیر (روی دستگاه) | **اضافه‌شده — backend دوم (`--pose-backend landmarker`)** |
| **MoveNet (TF Hub / TF.js / TFLite)** | ✅ | ✅ | Apache-2.0 | ✅ مجاز | ❌ خیر | فقط بررسی شد؛ نصب نشد — پیشنهاد برای backend آزمایشی آینده |
| **RTMPose / MMPose** | ✅ | ✅ | Apache-2.0 | ✅ مجاز | ❌ خیر | فقط بررسی شد؛ برای نسخهٔ سالن/چندنفرهٔ آینده |
| **YOLO-Pose (Ultralytics)** | جزئی | ✅ | **AGPL-3.0 یا تجاری پولی** | ⚠️ فقط با لایسنس پولی | ❌ خیر | **رد — AGPL محصول تجاری را پیچیده می‌کند** |
| **OpenPose (CMU)** | ❌ | محدود | غیرتجاری؛ لایسنس تجاری **ورزش را مستثنی می‌کند** | ❌ | ❌ | **رد — لایسنس برای ورزش ممنوع** |
| APIهای تجاری (Kemtai، Sency، Exer، Sportsbox…) | ❌ | ❌ | اختصاصی | پولی | ✅ بله | **رد — پولی + ارسال ویدئو به سرور + تحریم** |

## جزئیات گزینه‌های مجاز

### اولویت ۱ — MediaPipe Pose Landmarker (Tasks API) — اضافه شد
- **رایگان/open-source:** بله، Apache-2.0 (Google AI Edge / MediaPipe).
- **اجرا:** کاملاً روی دستگاه؛ مدل `.task` یک‌بار دانلود و محلی اجرا می‌شود. هیچ ویدئویی به سرور ارسال نمی‌شود.
- **چرا انتخاب شد:** برای image/video/live-stream طراحی شده، خروجی ۳۳ landmark بدن + `presence` (که legacy ندارد) + world landmarks متریک می‌دهد، و با مسیر آیندهٔ موبایل/وب هم‌خوان است (همان Tasks API).
- **استفادهٔ تجاری:** بدون مانع (Apache-2.0).
- **منبع لایسنس:** https://github.com/google-ai-edge/mediapipe (Apache-2.0) · مدل: https://ai.google.dev/edge/mediapipe/solutions/vision/pose_landmarker
- **وضعیت:** کنار legacy اضافه شد؛ پیش‌فرض همچنان legacy تا مقایسه برتری را نشان دهد.

### legacy — MediaPipe solutions.pose — backend فعلی
- Apache-2.0، روی دستگاه، رایگان. بدون تغییر باقی ماند تا ابزار فعلی خراب نشود.

### اولویت ۲ — MoveNet — فقط بررسی شد
- **رایگان/open-source:** بله، Apache-2.0. مدل از TF Hub.
- **اجرا:** روی دستگاه (TF.js در مرورگر، TFLite روی موبایل، TF در پایتون).
- **چرا فعلاً نصب نشد:** افزودن TensorFlow به محیط فعلی سنگین است و ریسک به‌هم‌ریختن وابستگی‌ها دارد؛ نفع فوری برای validation نسبت به Pose Landmarker ندارد. به‌عنوان backend آزمایشی سوم در آینده قابل افزودن است (۱۷ keypoint، سریع، بدون world-landmark سه‌بعدی).
- **منبع:** https://www.tensorflow.org/hub/tutorials/movenet (Apache-2.0).

### اولویت ۳ — RTMPose / MMPose — فقط بررسی شد
- **رایگان/open-source:** بله، Apache-2.0 (OpenMMLab).
- **اجرا:** محلی روی مک ممکن است، اما نصب سنگین (PyTorch + mmcv + mmengine + mmpose) و پیچیده است؛ روی GPU بهترین است.
- **مناسب سالن:** بله — top-down/bottom-up، چندنفره، قابل fine-tune؛ برای نسخهٔ سالن/چندنفره گزینهٔ قوی است.
- **چرا فعلاً نصب نشد:** برای MVP موبایل/validation اولویت فوری ندارد و حجم/پیچیدگی نصب می‌تواند محیط فعلی را سنگین کند. خروجی ONNX آن برای استقرار آینده عالی است.
- **منبع:** https://github.com/open-mmlab/mmpose (Apache-2.0) · RTMPose: https://github.com/open-mmlab/mmpose/tree/main/projects/rtmpose

## گزینه‌های رد‌شده (و چرا)
- **YOLO-Pose (Ultralytics):** کد و مدل AGPL-3.0. AGPL یک copyleft شبکه‌ای است؛ سرو کردن مدل روی شبکه، الزام open-source کردن کل محصول را ایجاد می‌کند. برای محصول تجاری بسته باید لایسنس Enterprise خرید. → برای این مرحله **رد**.
- **OpenPose:** لایسنس آکادمیک/غیرتجاری؛ لایسنس تجاری CMU صراحتاً **حوزهٔ ورزش را مستثنی می‌کند**. → **رد**.
- **APIهای تجاری (Kemtai/Sency/Exer/Sportsbox…):** پولی، ویدئو را به سرور خودشان می‌فرستند، و برای تیم ایرانی به‌دلیل تحریم/پرداخت غیرقابل‌دسترس‌اند. → **رد**.

## جمع‌بندی لایسنس
هر دو backendِ نصب‌شده (legacy و landmarker) **Apache-2.0، رایگان، open-source و کاملاً محلی** هستند و هیچ مانع تجاری یا وابستگی خارجی ایجاد نمی‌کنند. مسیر آیندهٔ خوداجرا و رایگان: **MediaPipe (موبایل/وب) + RTMPose/MMPose (سالن/چندنفره)** — همگی Apache-2.0.
