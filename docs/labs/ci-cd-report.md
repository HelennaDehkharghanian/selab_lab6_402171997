# آزمایش ششم، CI/CD با GitHub Actions و استقرار خودکار

هلنا دهخوارقانیان | ۴۰۲۱۷۱۹۹۷ | آزمایشگاه مهندسی نرم‌افزار

مخزن برنامه: https://github.com/HelennaDehkharghanian/selab_lab6_402171997  
شاخه: `experiment/ci-cd`  
مخزن سایت: https://github.com/HelennaDehkharghanian/selab-lab6-pages  
سایت منتشرشده: https://helennadehkharghanian.github.io/selab-lab6-pages/

## ۱. راه‌اندازی و وضعیت پایه

شاخهٔ `experiment/ci-cd` از کامیت `9a9f23b` آزمایش پنجم ساخته شد. تنظیمات Docker، Nginx و PostgreSQL همان آزمایش قبلی ماند. پروژه با Compose بالا آمد و سه نمونهٔ بک‌اند پشت Nginx جواب دادند.

در اجرای پایه، پورت ۸۰۸۰ اشغال بود و تلاش اول شکست خورد. اجرای بعدی روی پورت دیگر موفق شد. پانزده درخواست `/api/whoami` همگی ۲۰۰ بودند و هر نمونه پنج پاسخ داد.

```text
HTTP {200: 15}
Instances {'4297ec9021fa': 5, '89df70260d93': 5, 'c68ad6f77001': 5}
```

آزمون‌های پایه و رگرسیون بدون تغییر اجرا شدند: ۳۱ آزمون، صفر شکست.

```text
Tests run: 31, Failures: 0, Errors: 0, Skipped: 0
BUILD SUCCESS
```

در آزمایش پنجم ساخت ایمیج، اجرای Compose، بررسی سلامت و توزیع بار دستی بود. در این آزمایش بررسی کیفیت، آزمون واحد، آزمون یکپارچگی با PostgreSQL، آزمون رابط، ساخت ایمیج، انتشار، استقرار، آزمون اولیه و بازگشت به نسخهٔ سالم خودکار شد. استقرار کانتینری روی اجراگر موقت GitHub Actions با Docker Compose انجام شد.

## ۲. پایپ‌لاین یکپارچه‌سازی

فایل `.github/workflows/ci.yml` با `push` و `pull_request` روی `experiment/ci-cd` اجرا می‌شود. مجوز پیش‌فرض فقط `contents: read` است. اجراگر روی `ubuntu-24.04` پین شده است.

اجرای Pull Request: https://github.com/HelennaDehkharghanian/selab_lab6_402171997/pull/1  
اجرای همان PR: https://github.com/HelennaDehkharghanian/selab_lab6_402171997/actions/runs/52600672963  
در این اجرا lint و آزمون‌ها و build موفق شدند. چون رویداد `pull_request` بود، `push` و `deploy` اجرا نشدند.

### کیفیت کد

کار `lint` برای فرانت‌اند ESLint و برای جاوا کامپایل با `-Xlint` و شکست روی warning است. یک `debugger` عمدی در `checks/course.js` گذاشته شد و پایپ‌لاین آن را گرفت.

کامیت خطا: https://github.com/HelennaDehkharghanian/selab_lab6_402171997/commit/0d8969dd33f6e9cd78a806fd3aa3dd9e98a1a23e  
اجرای ناموفق: https://github.com/HelennaDehkharghanian/selab_lab6_402171997/actions/runs/52586612808

```text
48:1  error  Unexpected 'debugger' statement  no-debugger
✖ 1 problem (1 error, 0 warnings)
```

بعد همان خطا در `a290ba5` برداشته شد. خروجی بررسی جاوا پس از رفع خطا در اجرای موفق بعدی:

```text
BUILD SUCCESS
Total time:  4.037 s
```

### آزمون بک‌اند

کار `test-backend` همهٔ آزمون‌های واحد و رگرسیون را اجرا می‌کند. سرویس PostgreSQL 16 با healthcheck بالا می‌آید. `PostgresIT` به همان پایگاه وصل می‌شود، یک ردیف می‌نویسد و دوباره می‌خواند. H2 و mock جای این آزمون را نگرفته‌اند.

خروجی اجرای موفق روی `09e0272`:

```text
Tests run: 31, Failures: 0, Errors: 0, Skipped: 0
BUILD SUCCESS
PostgreSQL database=lab6 inserted and read id=7
Tests run: 1, Failures: 0, Errors: 0, Skipped: 0
```

روی کامیت رفع باگ `9191cac` دوباره ۳۲ آزمون اجرا شد و همه سبز بودند.

نمونه‌ای که آزمون واحد معمولاً نمی‌بیند: اگر نام جدول یا ستون در پایگاه واقعی با موجودیت فرق کند، آزمون واحد با شیء حافظه سبز می‌ماند، ولی خواندن و نوشتن روی PostgreSQL شکست می‌خورد.

### آزمون فرانت‌اند

سه آزمون واحد روی `format.js` اجرا شد: نمرهٔ صفر، وضعیت درس، و تاریخ نامعتبر.

```text
ok 1 - zero is a grade, an absent grade has its own label
ok 2 - published and draft courses have distinct labels
ok 3 - invalid dates are safe to display
# tests 3
# pass 3
# fail 0
```

آزمون سرتاسری با Playwright، از طریق Nginx، ایجاد و مشاهدهٔ درس را روی برنامهٔ واقعی انجام می‌دهد. برنامهٔ پایه ویرایش و حذف درس ندارد. برای رعایت قید «رفتار اصلی برنامه عوض نشود»، این دو عمل فقط داخل کپی موقت آزمون با `checks/prepare-e2e.py` اضافه می‌شوند و وارد کد اصلی نمی‌شوند. درخواست‌ها mock نیستند.

```text
POST /api/courses 200
PATCH /api/courses/6 204
DELETE /api/courses/6 204
CRUD passed through Nginx, including reload after edit and delete
```

اجرای موفق همین آزمون‌ها: https://github.com/HelennaDehkharghanian/selab_lab6_402171997/actions/runs/52594570363

### وابستگی کارها

```text
lint -----------\
test-backend ----> build --> push --> deploy
test-frontend --/
```

`lint`، `test-backend` و `test-frontend` مستقل‌اند و موازی اجرا می‌شوند. `build` با `needs` به هر سه وابسته است. `push` به `build` وابسته است و فقط روی `push` به `experiment/ci-cd` اجرا می‌شود. `deploy` به `push` وابسته است.

اگر یکی از آزمون‌ها یا lint شکست بخورد، همان کار قرمز می‌شود. دو کار موازی دیگر ممکن است تمام شوند، ولی `build` و در نتیجه `push` و `deploy` شروع نمی‌شوند. در اجرای باگ عمدی همین اتفاق افتاد: `test-backend` قرمز شد و سه کار بعدی `skipped` ماندند.

## ۳. ساخت و انتشار ایمیج

کار `build` بعد از موفقیت lint و آزمون‌ها، با Buildx و کش لایه، ایمیج بک‌اند و Nginx را می‌سازد. روی همان اجراگر GitHub، با یک نسخهٔ کد:

```text
No cache: 40.477s | Cache: 1.424s | Change: -96.48%
```

ساخت با کش حدود ۹۶٫۴۸ درصد کوتاه‌تر شد. شرط دو اندازه‌گیری یکی بود: همان کامیت، همان اجراگر، و همان Dockerfile.

کار `push` همان فایل `images.tar` ساخته‌شده در `build` را load می‌کند، شناسه‌ها را با `ids.txt` مقایسه می‌کند و هر ایمیج را با تگ SHA و `latest` می‌فرستد. ایمیج دوباره ساخته نمی‌شود. چون `build` و `push` روی دو runner جدا هستند، انتقال با artifact انجام می‌شود.

انتشار اول موفق:

```text
Pushing ghcr.io/helennadehkharghanian/selab_lab6_402171997-backend:09e0272137f83b167fa1dca30dad0ee57a94dd53
09e0272137f83b167fa1dca30dad0ee57a94dd53: digest: sha256:7605c7cba53134d6989b4139749351c1e8495025072dffb3f55656b71fd23dd7
latest: digest: sha256:7605c7cba53134d6989b4139749351c1e8495025072dffb3f55656b71fd23dd7
Pushing ghcr.io/helennadehkharghanian/selab_lab6_402171997-nginx:09e0272137f83b167fa1dca30dad0ee57a94dd53
09e0272137f83b167fa1dca30dad0ee57a94dd53: digest: sha256:7995e6bdf286c34556646ed604daa3c5917a5231e4daca6f51ed290cf18acc84
latest: digest: sha256:7995e6bdf286c34556646ed604daa3c5917a5231e4daca6f51ed290cf18acc84
```

صفحهٔ بسته‌ها:

- https://github.com/HelennaDehkharghanian/selab_lab6_402171997/pkgs/container/selab_lab6_402171997-backend
- https://github.com/HelennaDehkharghanian/selab_lab6_402171997/pkgs/container/selab_lab6_402171997-nginx

هر دو بسته عمومی هستند. بعد از رفع باگ، تگ `latest` بک‌اند به `sha256:20bce86aad88131408ad17e56e87a881985cbd5e2bb8b2f5fbc758873df56b07` و Nginx به `sha256:034728060678aae56f7d4716b3aad56f0cb58e93706aaed8e0e32ac64b2bafe1` رسید.

احراز هویت GHCR با `GITHUB_TOKEN` است. Personal Access Token ساخته نشده. فقط کار `push` مجوز `packages: write` دارد. بقیهٔ کارها این مجوز را ندارند، چون نوشتن بسته برای lint یا آزمون لازم نیست و اگر فایلی دستکاری شود دامنهٔ آسیب کمتر می‌ماند. کار `deploy` فقط `packages: read` دارد. رمز پایگاه داده در استقرار از مقدار تصادفی همان اجرا ساخته و در لاگ mask می‌شود.

## ۴. استقرار خودکار و بازگشت

فایل `docker-compose.prod.yml` ایمیج را با تگ نسخه از GHCR می‌گیرد و `build` ندارد. سه نمونهٔ بک‌اند، حجم پایدار PostgreSQL، شبکهٔ جدا، healthcheck و ورود فقط از Nginx حفظ شده است. مسیر `/api/whoami` علاوه بر نام نمونه، نسخه را هم برمی‌گرداند. پارامتر `delayMs` آزمایش پنجم مانده است.

نمونهٔ پاسخ پس از استقرار موفق `27bb55d`:

```json
{"instance": "2979b5e84622", "version": "27bb55df7643b8136ff4b77dbba52702c645eab4"}
```

کار `deploy` کد منبع برنامه را checkout نمی‌کند؛ فقط `deploy` و `docker-compose.prod.yml` را می‌گیرد. روی اجراگر موقت، اگر محیط خالی باشد، اول نسخهٔ `deploy/first-version` یعنی `09e0272137f83b167fa1dca30dad0ee57a94dd53` بالا می‌آید، سه نمونه دیده می‌شود و درس آزمایشی ساخته می‌شود. بعد نسخهٔ همان کامیت مستقر می‌شود.

```text
Starting 09e0272137f83b167fa1dca30dad0ee57a94dd53 database host db
GET /api/whoami 200 {'version': '09e0272137f83b167fa1dca30dad0ee57a94dd53', 'instance': 'de5bc9e74f6d'} instances ['3631e0b62410', '95a2d2a90797', 'de5bc9e74f6d']
POST /api/courses 200 6 CI-572365594777849
GET /api/courses/6 200 code=CI-572365594777849 title=آزمون ماندگاری درس
Healthy release recorded: 09e0272137f83b167fa1dca30dad0ee57a94dd53
Starting 27bb55df7643b8136ff4b77dbba52702c645eab4 database host db
GET /api/whoami 200 {'instance': '2979b5e84622', 'version': '27bb55df7643b8136ff4b77dbba52702c645eab4'} instances ['11dcb5c6eec3', '2979b5e84622', '40d820c993ae']
GET /api/courses/6 200 code=CI-572365594777849 title=آزمون ماندگاری درس
Healthy release recorded: 27bb55df7643b8136ff4b77dbba52702c645eab4
Switch and smoke test: 19.55s
```

اجرای موفق استقرار: https://github.com/HelennaDehkharghanian/selab_lab6_402171997/actions/runs/52595418837

`concurrency` با `cancel-in-progress: false` جلوی دو استقرار هم‌زمان را می‌گیرد و استقرار جاری را نیمه‌کاره قطع نمی‌کند. قبل از تعویض، SHA و تنظیمات نسخهٔ سالم نگه داشته می‌شود. برای اندازه‌گیری قطعی، هر سه نمونهٔ قبلی قبل از نمونه‌های جدید متوقف می‌شوند. پایگاه داده پاک نمی‌شود.

آزمون اولیه تا آماده شدن هر سه نمونه صبر می‌کند، نسخه را از `/api/whoami` با SHA مورد انتظار مقایسه می‌کند، سه شناسهٔ نمونه را از مسیر Nginx می‌بیند و درس قبلی را می‌خواند. پاسخ نسخهٔ قبلی آزمون را قبول نمی‌کند.

### استقرار ناموفق و بازگشت

در `167ba73` فقط تنظیم استقرار عوض شد: میزبان پایگاه داده `missing-db` شد. آزمون و انتشار موفق ماندند. هر سه نمونه unhealthy شدند. پایپ‌لاین بدون ساخت دوباره، نسخهٔ `09e0272` را با تنظیم سالم `db` برگرداند. درس قبلی خوانده شد. خود کار استقرار ناموفق ماند.

```text
Starting 167ba73f430c339f9f2cb9fd494710d271e2eef3 database host missing-db
Readiness: ['exited unhealthy', 'exited unhealthy', 'exited unhealthy']
DEPLOY FAILED: backend stopped before becoming ready
Starting 09e0272137f83b167fa1dca30dad0ee57a94dd53 database host db
GET /api/whoami 200 {'version': '09e0272137f83b167fa1dca30dad0ee57a94dd53', 'instance': 'd1b6c175ff9e'} instances ['45a3c070ade6', 'd1134634f6e1', 'd1b6c175ff9e']
GET /api/courses/6 200 code=CI-572690033027836 title=آزمون ماندگاری درس
ROLLBACK OK: 09e0272137f83b167fa1dca30dad0ee57a94dd53 course CI-572690033027836
```

اجرای ناموفق استقرار: https://github.com/HelennaDehkharghanian/selab_lab6_402171997/actions/runs/52596398515

اگر نسخهٔ سالم قبلی نباشد، اسکریپت خطا می‌دهد و کار را ناموفق تمام می‌کند.

### استقرار موفق نسخهٔ بعد

تنظیم اشتباه در `5a9c850` برداشته شد. روی اجراگر موقت دوباره اول نسخهٔ اول راه افتاد و بعد نسخهٔ بازیابی‌شده مستقر شد. سه نمونه از مسیر Nginx جواب دادند و درس قبلی خوانده شد.

```text
Starting 5a9c8504d6063bce6ff3316e7c91eb63c545da54 database host db
GET /api/whoami 200 {'version': '5a9c8504d6063bce6ff3316e7c91eb63c545da54', 'instance': '9f57b93d8d4c'} instances ['1eabd194b173', '9f57b93d8d4c', 'de76bd3cad2a']
GET /api/courses/6 200 code=CI-573130521354967 title=آزمون ماندگاری درس
Healthy release recorded: 5a9c8504d6063bce6ff3316e7c91eb63c545da54
Switch and smoke test: 20.60s
```

اجرای موفق بعد از بازگشت: https://github.com/HelennaDehkharghanian/selab_lab6_402171997/actions/runs/52597640965

### اندازه‌گیری قطعی در استقرار موفق

اسکریپت پایش قبل از توقف نسخهٔ قبلی شروع شد و تا آمادگی نسخهٔ بعد ادامه داشت. نرخ ۲ درخواست در ثانیه، مهلت هر پاسخ ۰٫۴ ثانیه. عددهای اجرای `27bb55d`:

```text
2 req/s timeout=0.4s total=45 failures=26 (57.78%) sampled=22.05s
First failure 2026-12-29T19:26:15.030+00:00, next success 2026-12-29T19:26:28.030+00:00, gap=13.000s
Estimated downtime 13.000s
```

پاسخ غیر ۲۰۰، خطای اتصال و timeout شکست حساب شد. قطعی از روی فاصلهٔ اولین شکست تا اولین موفقیت بعدی حدود ۱۳ ثانیه برآورد شد. چون توقف هر سه نمونه قبل از راه‌اندازی نسخهٔ جدید اجباری بود، این قطعی با روش توقف-اول سازگار است. اگر نمونه‌ها یکی‌یکی عوض شوند و نمونهٔ جدید قبل از حذف نمونهٔ قدیم آماده شود، این فاصله کوتاه‌تر می‌شود. آن روش در این آزمایش پیاده نشده و برای مقایسه با آزمایش بعد نگه داشته می‌شود.

در بازگشت ناموفق، قطعی طولانی‌تر بود چون علاوه بر تعویض، راه‌اندازی ناموفق و بازگشت هم انجام شد:

```text
2 req/s timeout=0.4s total=60 failures=41 (68.33%) sampled=29.58s
Estimated downtime 20.500s
```

## ۵. جلوگیری از انتشار نسخهٔ معیوب

باگ منطقی در `0c89cbf` گذاشته شد: شرط `delayMs` به‌جای ۱۰۰۰۰، ۱۰۰۰۱ را هم قبول می‌کرد. آزمون جدید `InstanceValidationTest` همین را گرفت. آزمون‌های قبلی حذف یا ضعیف نشدند.

کامیت باگ: https://github.com/HelennaDehkharghanian/selab_lab6_402171997/commit/0c89cbfb4c21fda67db371ca5cb7aec1d76df1e2  
اجرای ناموفق: https://github.com/HelennaDehkharghanian/selab_lab6_402171997/actions/runs/52598861898

```text
InstanceValidationTest.rejectsDelayOverTenSecondsBeforeSleeping:17 Expected BadRequestException to be thrown, but nothing was thrown.
Tests run: 32, Failures: 1, Errors: 0, Skipped: 0
BUILD FAILURE
```

در همان اجرا `lint` و `test-frontend` موفق شدند، ولی `build` و `push` و `deploy` اجرا نشدند. digest تگ `latest` قبل و بعد از این اجرا یکی ماند:

```text
backend latest قبل و بعد: sha256:81b251e6c71275c015bd2b41bbef9a3fb503cb4ced4d7887fd27abb7d9c3d202
nginx latest قبل و بعد:   sha256:bd24f7bf4946231c4eb3dd965c40dea90d7b978a6211f784e3e147b6f93dd8d0
```

بدون تغییر یا حذف آزمون، شرط در `9191cac` به حد مجاز برگشت. ۳۲ آزمون سبز شد و کل پایپ‌لاین از جمله استقرار موفق شد.

کامیت رفع باگ: https://github.com/HelennaDehkharghanian/selab_lab6_402171997/commit/9191cacf7bd14a19173543a7e400c1da1b627d2e  
اجرای موفق: https://github.com/HelennaDehkharghanian/selab_lab6_402171997/actions/runs/52599325568

```text
Tests run: 1, Failures: 0, Errors: 0, Skipped: 0 -- in ir.ac.sharif.selab.InstanceValidationTest
Tests run: 32, Failures: 0, Errors: 0, Skipped: 0
BUILD SUCCESS
GET /api/whoami 200 {'version': '9191cacf7bd14a19173543a7e400c1da1b627d2e', 'instance': '91176c3d37b1'} instances ['0ee34be2ad73', '32817f75a7d9', '91176c3d37b1']
GET /api/courses/6 200 code=CI-573707516539567 title=آزمون ماندگاری درس
Healthy release recorded: 9191cacf7bd14a19173543a7e400c1da1b627d2e
```

اگر این آزمون نبود، پایپ‌لاین باگ را نمی‌دید؛ lint و بقیهٔ آزمون‌ها این شرط را پوشش نمی‌دادند و نسخهٔ معیوب می‌توانست ساخته و مستقر شود. این ترتیب همان چرخهٔ قرمز-سبز است: اول آزمون شکست را نشان می‌دهد، بعد فقط کد محصول اصلاح می‌شود، بعد همان آزمون سبز می‌شود.

دو شکست بخش ۴ و ۵ فرق دارند. در بخش ۵ آخرین کار اجراشده آزمون است و ساخت شروع نمی‌شود. در بخش ۴ آزمون و انتشار موفق بودند و شکست در استقرار رخ داد؛ آخرین مرحلهٔ موفق انتشار بود و بعد بازگشت اجرا شد.

## ۶. سایت ایستا

مخزن جدا با Vite و React ساخته شد. سه مسیر `#path`، `#tests` و `#restore` دارد. دو مؤلفهٔ قابل استفادهٔ مجدد `Stage` و `Circuit` هستند. خروجی `vite build` ایستا است و به سرور برنامه وابسته نیست. `base` روی `/selab-lab6-pages/` تنظیم شده است.

دو آزمون Vitest مؤلفه‌ها را بررسی کرد. آزمون Playwright روی خروجی ساخته‌شده و سرور فایل ایستا، پیمایش سه صفحه و نمایش عنوان را دید.

```text
Tests  2 passed (2)
OK http://127.0.0.1:41085/selab-lab6-pages/#path از کد تا اجرا
OK http://127.0.0.1:41085/selab-lab6-pages/#tests یک درس تازه
OK http://127.0.0.1:41085/selab-lab6-pages/#restore اگر نسخهٔ تازه کار نکرد
```

فایل `.github/workflows/pages.yml` دو کار دارد. `build` کد را می‌گیرد، وابستگی را نصب می‌کند، lint و آزمون واحد را اجرا می‌کند، سایت را می‌سازد، آزمون سرتاسری را روی همان خروجی اجرا می‌کند و artifact را با `actions/upload-pages-artifact` می‌فرستد. `deploy` به موفقیت `build` وابسته است، محیط `github-pages` و مجوزهای `pages: write` و `id-token: write` دارد و با `actions/deploy-pages` منتشر می‌کند. اگر آزمونی شکست بخورد، کار انتشار شروع نمی‌شود. پایپ‌لاین با push به `main` اجرا می‌شود.

منبع انتشار مخزن روی GitHub Actions است. اجرای اول روی `ubuntu-latest` شکست خورد: https://github.com/HelennaDehkharghanian/selab-lab6-pages/actions/runs/52587084095  
اجرای موفق انتشار: https://github.com/HelennaDehkharghanian/selab-lab6-pages/actions/runs/52587924939

بعد یک تغییر قابل مشاهده در زیرنویس سایت داده شد: «سه نسخهٔ برنامه پشت Nginx از یک پایگاه داده استفاده می‌کنند». بدون استقرار دستی، پایپ‌لاین دوباره اجرا شد و سایت زنده همان متن را نشان داد.

کامیت تغییر: https://github.com/HelennaDehkharghanian/selab-lab6-pages/commit/a84e80a  
اجرای به‌روزرسانی: https://github.com/HelennaDehkharghanian/selab-lab6-pages/actions/runs/52597909147  
سایت: https://helennadehkharghanian.github.io/selab-lab6-pages/

## ۷. پرسش‌های نظری

۱. **غلط.** در تحویل پیوسته، نسخهٔ آزموده‌شده همیشه آمادهٔ انتشار است. گروه می‌تواند برای استقرار نهایی تأیید انسانی بخواهد. استقرار پیوسته این گام را هم خودکار می‌کند.

۲. **درست.** گیت‌هاب در شروع هر کار یک توکن موقت می‌سازد. برای استفاده از `GITHUB_TOKEN` لازم نیست خودمان آن را در قسمت رمزهای مخزن ذخیره کنیم.

۳. **غلط.** ترتیب نوشتن کارها در فایل، ترتیب اجرا را تعیین نمی‌کند. تا زمانی که وابستگی تعریف نشده باشد، کارها با وجود اجراکنندهٔ آزاد می‌توانند هم‌زمان شروع شوند.

۴. **غلط.** برچسب `latest` می‌تواند به ایمیج تازه‌ای اشاره کند، حتی اگر استقرار آن شکست خورده باشد. برای بازگشت، شناسهٔ نسخهٔ سالم و تنظیماتش را نگه می‌داریم. برای شناسایی دقیق محتوای ایمیج، چکیدهٔ آن مطمئن‌تر است.

۵. **غلط.** فرایند جاوا ممکن است زنده باشد اما هنوز ارتباط با پایگاه داده برقرار نشده باشد. پیش از فرستادن درخواست کاربر باید آمادگی نمونه را هم سنجید.

۶. **غلط.** به‌روزرسانی تدریجی احتمال قطعی را کم می‌کند. بررسی نادرست آمادگی، قطع اتصال‌های باز یا ناسازگاری دو نسخه با پایگاه داده هنوز می‌تواند باعث شکست درخواست شود.

۷. **غلط.** گیت‌هاب پیجز فایل‌های ایستا را تحویل می‌دهد. کد سرورِ برنامهٔ نکست در این محیط اجرا نمی‌شود و برای اجرای آن به سرویس جدا نیاز است.

۸. **درست.** مجوز `id-token: write` به کار استقرار اجازه می‌دهد یک توکن هویت موقت بگیرد. اکشن رسمی همراه مجوز نوشتن صفحات می‌تواند از همین سازوکار استفاده کند.

### مقایسهٔ سه روش انتشار

در روش **تدریجی** هر بار بخشی از نمونه‌ها عوض می‌شوند. مصرف منابع نزدیک به ظرفیت معمول می‌ماند، اما بازگشت زمان می‌برد و مدتی دو نسخه باید هم‌زمان کار کنند. برای سرویس پرترافیکی که ظرفیت اضافهٔ محدودی دارد و نسخه‌هایش با هم سازگارند انتخاب مناسبی است.

در روش **آبی و سبز** محیط دوم را کامل آماده می‌کنیم و بعد مسیر درخواست‌ها را عوض می‌کنیم. برگشت مسیر سریع است ولی تا مدتی به منابع هر دو محیط نیاز داریم. اگر نسخهٔ تازه ایراد پنهان داشته باشد، پس از جابه‌جایی همهٔ کاربران آن را می‌بینند. برای ثبت‌نام دانشگاه که توقف سرویس در زمان اوج پرهزینه است، این هزینهٔ اضافه می‌تواند توجیه داشته باشد.

در روش **قناری** ابتدا تعداد کمی از کاربران به نسخهٔ جدید می‌رسند. اگر خطا یا زمان پاسخ زیاد شود، سهم نسخهٔ تازه را به صفر برمی‌گردانیم. هزینهٔ محیط دوم معمولاً کمتر از روش آبی و سبز است ولی به مسیریابی و سنجش دقیق نیاز داریم. برای تغییر الگوریتم پیشنهاد درس، بررسی بازخورد گروه کوچک از تغییر هم‌زمان برای همه کم‌خطرتر است.

### دو نسخه با یک پایگاه داده

فرض کنیم نسخهٔ قبلی عنوان درس را از ستون قدیمی بخواند. اگر نسخهٔ جدید همان ستون را حذف کند، درخواست‌هایی که به نسخهٔ قبلی می‌رسند شکست می‌خورند. ابتدا ستون جدید را اضافه می‌کنیم، داده‌های قدیمی را به آن انتقال می‌دهیم و مدتی در هر دو ستون می‌نویسیم. بعد از کنترل یکسان بودن اطلاعات، خواندن را به ستون جدید منتقل می‌کنیم. حذف ستون قدیمی را تا پایان دورهٔ بازگشت عقب می‌اندازیم. برگرداندن ایمیج، ستونی را که حذف شده یا داده‌ای را که از دست رفته برنمی‌گرداند.

### اگر وابستگی انتشار به آزمون حذف شود

در این حالت ممکن است نسخهٔ معیوب حتی با آزمون قرمز منتشر شود. برای شاخهٔ مقصد می‌توان بررسی موفق آزمون‌ها را اجباری و ارسال مستقیم را محدود کرد. این روش جلوی تغییر محتوای خود آزمون را نمی‌گیرد. راه دوم تعیین بازبین مسئول برای پوشهٔ گردش‌کار و الزام تأیید او پیش از ادغام است. این کار بازبینی را کندتر می‌کند و به دقت بازبین وابسته است. محدود کردن مجوز نوشتن بسته‌ها به کار انتشار هم دامنهٔ آسیب را کم می‌کند، ولی جای بازبینی فایل را نمی‌گیرد.

### میزبانی سایت

برای یک راهنمای ایستا، گیت‌هاب پیجز نگهداری کمی می‌خواهد. بعد از ساخت، فایل‌ها منتشر می‌شوند و مدیریت سرور و به‌روزرسانی آن بر عهدهٔ ما نیست. در مقابل، با کانتینر و Nginx می‌توانیم مسیریابی، سرآیندها، زمان نگهداری فایل‌ها و محدودیت درخواست را کنترل کنیم، اما تأمین میزبان، پایش و نگهداری آن هم هزینه دارد. اگر سایت ورود کاربر و ذخیره‌سازی لازم داشته باشد، درخواست‌های برنامه را به سرویس سمت سرور می‌فرستم و پایگاه داده را در شبکهٔ داخلی نگه می‌دارم. می‌توان رابط ایستا را روی پیجز نگه داشت یا برای یکسان بودن مبدأ، رابط و مسیر برنامه را پشت یک پراکسی گذاشت.

## استفاده از هوش مصنوعی

در پیاده‌سازی پایپ‌لاین، اجرای بعضی دستورها و تنظیم گزارش از ابزار هوش مصنوعی کمک گرفته شد. خروجی‌های این گزارش از اجرای واقعی GitHub Actions، GHCR و GitHub Pages آمده‌اند.

## منابع

- [وابستگی و مجوز کارها در گیت‌هاب](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax)
- [توکن موقت گیت‌هاب](https://docs.github.com/en/actions/concepts/security/github_token)
- [انتشار سایت با گردش‌کار اختصاصی](https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages)
- [به‌روزرسانی تدریجی در کوبرنتیز](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/)
- [انتشار آبی و سبز](https://martinfowler.com/bliki/BlueGreenDeployment.html)
