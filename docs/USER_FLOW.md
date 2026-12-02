# VYRON — الـUser Flow والـArchitecture

الرسومات صور جاهزة للعرض في فولدر [assets/diagrams](../assets/diagrams). الترتيب المقترح في العرض:

| # | الرسمة | بتوضح إيه |
|---|---|---|
| 1 | [مكونات النظام](../assets/diagrams/1-architecture.png) | كل حاجة شغالة فين: Docker وn8n وEvolution وngrok، وGoogle، والـAI |
| 2 | [رحلة رسالة العميل](../assets/diagrams/2-message-journey.png) | من أول ما الرسالة توصل لحد ما الرد يرجع، والأدوات اللي الـAI بيستخدمها |
| 3 | [الفورمز](../assets/diagrams/3-forms.png) | فورم التمرين وفورم القياسات خطوة بخطوة |
| 4 | [رحلة المدرب](../assets/diagrams/4-coach-journey.png) | يجهّز العميل، وبعدين التقرير والداشبورد، وإمتى يتدخل |
| 5 | [يوم كامل](../assets/diagrams/5-daily-cycle.png) | العميل والبوت والمدرب على مدار اليوم |
| 6 | [الشيت](../assets/diagrams/6-data-map.png) | كل تاب: أعمدته، ومين بيكتب فيه، ومين بيقرا منه |

> **لو عايز تعدّل رسمة:** الكود في `tools/diagrams.py`. عدّل النص، وشغّل من فولدر المشروع:
> `python tools/diagrams.py`
> بيرسم الصور بكروم من غير نت.

---

### الـworkflows في جملة

| الـworkflow | بيشتغل إمتى | بيعمل إيه |
|---|---|---|
| `Main` | كل رسالة واتساب | يتأكد إن الرقم في الشيت، ويفرّق بين المدرب والعميل، ويوصّل رسالة العميل للـAI Agent |
| `WhatsApp input` | جوه Main | يحوّل الفويس والصورة لنص (الصور: Gemini ولو وقع موديل OpenRouter، الفويس: OpenRouter) |
| `Buffer 15s` | جوه Main | يجمع الرسايل اللي ورا بعض في رسالة واحدة |
| `log_food` | أداة للـAI | يحسب السعرات من `Foods`، ويقارن بالخطة، ويكتب `FoodLog`، ويرجّع حساب اليوم |
| `save_note` | أداة للـAI | يكتب ملاحظة للمدرب في `Notes` |
| `Workout form` | العميل يفتح اللينك | فورم التمرين، ويكتب `WorkoutLog` |
| `Measure form` | العميل يفتح اللينك | فورم القياسات والصورة، ويبعت كارت قبل وبعد |
| `Clients 9PM` | كل يوم 9 بالليل | تذكير للي ناقصه حاجة |
| `Coach report 11:55PM` | كل يوم 11:55 بالليل | تقرير المدرب، وصف لكل عميل في `Daily` |
| `Coach summary` | المدرب يبعت رقم عميل | ملخص الأسبوع وآخر 3 صور |
| `Dashboard` | المدرب يفتح اللينك | صفحة الداشبورد من بيانات `Daily` و`WorkoutLog` |
| `VYRON Error Alert` | أي workflow يقع | رسالة واتساب فيها الغلطة |
| `VYRON public pages` | Google بيفتحها | صفحتين Home وPrivacy اللي Google طالبهم. **متعملهاش Unpublish** |
| `VYRON links` | الواتساب يعرض معاينة لينك فورم، أو العميل يدوس عليه | صفحة وسيطة (`/webhook/link/vyron-workout` و`/webhook/link/vyron-measure`) فيها صورة VYRON، وبتحوّل للفورم. والصورة نفسها على `/webhook/vyron-og` من Drive |

### تغيير صورة معاينة اللينك
الصورة ملف على Google Drive اسمه **VYRON link image.jpg** (في My Drive). نود `Get link image` في workflow `VYRON links` بيجيبها من هناك.

- **الطريقة الأسهل (من غير ما تفتح n8n):** في Drive، كليك يمين على الملف، **File information** ثم **Manage versions** ثم **Upload new version**، وارفع الصورة الجديدة. اللينك بيفضل زي ما هو، فالبوت هيبعت الصورة الجديدة على طول.
- **لو رفعت ملف جديد بدل التحديث:** افتح نود `Get link image`، وحط لينك الملف الجديد في خانة File، وبعدين Publish.
- **مواصفات الصورة:** JPG، مقاس 1200×630، وأقل من 300 KB. مصدر التصميم الحالي في `tools/logo.py`، والصورة نفسها في `assets/brand/vyron-og.jpg`.
- **اللي بيتغير:** الرسايل الجديدة بس. الرسايل اللي اتبعتت قبل كده بتفضل بالصورة القديمة.
