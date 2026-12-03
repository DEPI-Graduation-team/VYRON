# لينك الـLive Application: النشر على GitHub Pages

**اللينك بعد النشر:** https://depi-graduation-team.github.io/VYRON/

الموقع جاهز في `submission/live/site/`، واتجرّب على الجهاز على 5 مقاسات: موبايل صغير 320، وموبايل 390، وتابلت 768، ولابتوب 1280، وشاشة كبيرة 1920. مفيش أخطاء، ولا scroll بالعرض، والزرار الأساسي باين من أول شاشة. فيه:

| الصفحة | فيها إيه |
|---|---|
| `/` | الصفحة الرئيسية: الفكرة، والفيديو، والمميزات، وإزاي بيشتغل، والرسومات، والأسئلة |
| `/dashboard/` | داشبورد المدرب الحقيقي **ببيانات الديمو بس** (6 عملاء، 8 أسابيع)، وفوقه شريط "نسخة عرض" |
| `/day/` | يوم مع البوت (من صفحة المنتور)، فيه رسايل حقيقية من البوت |
| `/privacy.html` و`/404.html` | صفحة الخصوصية، وصفحة "مش موجود" |

---

## الخطوات

> **الموقع منشور وشغال** (2026-12-03). لو عدّلت حاجة، كرر خطوة 2 بس. ولينك الموقع اتحط كمان في خانة About في الريبو.

### 1. الريبو لازم يبقى Public ✅ اتعمل 2026-12-03
GitHub Pages مجاني بس للريبو الـPublic. الأمر ده متشغّل خلاص، ومكتوب هنا للرجوع بس:
```powershell
gh repo edit DEPI-Graduation-team/VYRON --visibility public --accept-visibility-change-consequences
```

### 2. ارفع الموقع على branch اسمه `gh-pages` ✅ اتعمل 2026-12-03
بيتعمل في فولدر مؤقت، فمش بيلمس شغل الـmain خالص:
```powershell
$src = "D:\ME\Koshary Fans' Projects\VYRON\submission\live\site"
$tmp = Join-Path $env:TEMP "vyron-pages"
Remove-Item -Recurse -Force $tmp -ErrorAction SilentlyContinue
New-Item -ItemType Directory $tmp | Out-Null
Copy-Item -Recurse -Force "$src\*" $tmp
Copy-Item -Force "$src\.nojekyll" $tmp
Copy-Item -Force "$src\..\..\video\vyron-demo.mp4" $tmp   # الفيديو مش متخزن في site على الـmain
git -C $tmp init -b gh-pages
git -C $tmp add -A
git -C $tmp commit -m "Publish VYRON site"
git -C $tmp remote add origin https://github.com/DEPI-Graduation-team/VYRON.git
git -C $tmp push -f origin gh-pages
```

### 3. فعّل GitHub Pages (مرة واحدة بس) ✅ اتعمل، والموقع شغال
```powershell
gh api -X POST repos/DEPI-Graduation-team/VYRON/pages -f "source[branch]=gh-pages" -f "source[path]=/"
```
استنى دقيقة أو اتنين، وبعدين افتح https://depi-graduation-team.github.io/VYRON/ **من نافذة Incognito**، عشان تتأكد إنه بيفتح من غير تسجيل دخول.

### 4. لما الفيديو يجهز
في `site/index.html`، أول سطر في الـscript:
```js
const VIDEO_URL = "vyron-demo.mp4";
```
حط لينك YouTube (Unlisted) أو لينك Google Drive (Anyone with the link) بين علامتين التنصيص، وبعدين كرر خطوة 2. الصفحة بتحوّل اللينك لفيديو جواها لوحدها. ولحد ما يتحط لينك، المكان بيظهر فيه "The video demo is being added".

### 5. ملحوظات
- **ضيف اللينك ده** في الـREADME، وفي سلايد 7 (Live App) في البريزنتيشن، وفي خانة Live Application في الفورم.
- **لو حبيت تبني الموقع تاني** ببيانات أحدث، استخدم `build_site.py`. السكريبت **بيشيل أي عميل حقيقي** ويسيب أرقام الديمو `2019000000xx` بس، وبعدين بيشيّك تاني. ولو لقى حاجة حقيقية بيقف ومبيكملش. (في البناء ده شال صف واحد حقيقي، صفك إنت من تقرير امبارح.)
- `submission/live/` نفسه (السكريبت والموقع) ينفع يترفع على الـmain كمان، كمرجع.
