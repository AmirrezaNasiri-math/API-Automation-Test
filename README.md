# Slice 0 COM — BDD API Automation

تمام پروژه با **pytest-bdd + requests + Allure** نوشته شده است. هر کدام از ۱۲ سناریوی سند یک فایل Feature دارد و هر یک از ۶۱ تست‌کیس سند به یک Scenario یا Scenario Outline داخل همان Feature تبدیل شده است. با احتساب جدول‌های Examples، مجموعه ۳۱۲ اجرای تعریف‌شده دارد. مجموعهٔ pytest جداگانه یا BDD موازی نداریم.

این پروژه فقط شبیه‌ساز مستقل COM را بررسی می‌کند. NGPG واقعی، برداشت واقعی از بانک یا حساب و فعال‌سازی واقعی در این محیط وجود ندارد. اسناد نسخهٔ ۲٫۲ نتیجهٔ آخرین اجرای ذخیره‌شدهٔ Allure را دارند: ۶۱ کیس، شامل ۴۰ موفق و ۲۱ ناموفق؛ ۳۱۲ مثال، شامل ۸۹ موفق و ۲۲۳ ناموفق. این به‌روزرسانی اسناد، اجرای مجدد تست‌های محصول نیست. 

## ساختار پروژه

```text
Slice0_Automation/
├── features/                  ۱۲ Feature مطابق ۱۲ سناریوی سند
│   ├── TS_S0_001_api_basics.feature
│   ├── TS_S0_002_ba_success.feature
│   ├── TS_S0_003_ba_failure.feature
│   ├── TS_S0_004_identity_and_isolation.feature
│   ├── TS_S0_005_required_and_null_fields.feature
│   ├── TS_S0_006_types_and_version.feature
│   ├── TS_S0_007_amounts.feature
│   ├── TS_S0_008_modes.feature
│   ├── TS_S0_009_authentication.feature
│   ├── TS_S0_010_ab_and_zero.feature
│   ├── TS_S0_011_gifts.feature
│   └── TS_S0_012_timeouts.feature
├── steps/
│   ├── conftest.py            گام‌های مشترک Given / When / Then
│   └── test_01_...py تا test_12_...py
│                              اتصال Featureها و گام‌های مخصوص هرکدام
├── conftest.py                Session، بررسی محیط و اطلاعات Allure
├── config.py                  آدرس سه سرور، اعتبارنامهٔ محلی و timeout
├── pytest.ini                 اجرای پیش‌فرض steps و markerها
├── requirements.txt           تمام کتابخانه‌های Python، شامل pytest-bdd
├── helpers/
│   ├── api.py                 ارسال درخواست و ثبت شواهد
│   ├── assertions.py          انتظارهای مشترک پاسخ
│   ├── payloads.py            خواندن نمونه و تغییر/خواندن فیلد
│   └── report.py              ضمیمه‌های Allure
├── test_data/
│   ├── samples/               چهار JSON شرکت بدون تغییر
│   └── case_catalog.json      شناسه و متن کیس‌ها از Excel نسخهٔ ۲.۲
├── simulator_configs/         تنظیم عادی، احراز هویت و timeout
├── postman_scripts/           کدهایی که خودت در Postman قرار می‌دهی
├── allurerc.mjs                تنظیم گزارش Allure 3
└── docs/
    ├── traceability.csv       سند → Feature → Case → فایل گام‌ها
    ├── BDD_GUIDE_FA.md         مفهوم و روش کار BDD
    ├── HOW_TO_READ_CODE_FA.md  ترتیب پیشنهادی خواندن کد
    ├── POSTMAN_GUIDE.md        محل قرار دادن کدها و ترتیب درخواست‌ها
    └── static_verification.json
```

توابع `test_...` قدیمی حذف شده‌اند. وجود پیشوند `test_` در فایل‌های steps فقط برای پیدا شدن آن‌ها توسط pytest است. آن‌ها Feature را با `scenarios(...)` به اجرا وصل می‌کنند و پیاده‌سازی گام‌ها را دارند؛ تست‌کیس تکراری داخلشان نوشته نشده است. POM، مرورگر یا کلاس لازم نداریم.

## ۱. آماده‌سازی PyCharm

پوشهٔ همین پروژه را باز کن و Interpreter را روی `.venv/bin/python` بگذار. در Terminal پایین PyCharm:

```bash
cd "/home/amirreza/Desktop/Interview_Task/Slice0_Automation"
source .venv/bin/activate
python -m pip install -r requirements.txt
```

برای آماده‌سازی یک محیط جدید، دستور بالا pytest-bdd و کتابخانه‌های لازم را نصب می‌کند. فایل جداگانهٔ requirements-bdd دیگر لازم نیست.

دستورها را در ترمینال وارد کن؛ اگر `>>>` می‌بینی، داخل Python هستی و ابتدا با `exit()` خارج شو.

## ۲. روشن کردن شبیه‌ساز در VS Code

پوشهٔ زیر را باز کن:

```text
/home/amirreza/Desktop/Interview_Task/Interview/fu-v3-simulator
```

در سه ترمینال جدا داخل همین پوشه، سرورها را روشن نگه دار. کپی تنظیم‌ها در پروژهٔ تست است و تنظیم اصلی شرکت تغییر نکرده است.

سرور عادی، پورت 8083:

```bash
python3 app.py --host 127.0.0.1 --port 8083 --config "/home/amirreza/Desktop/Interview_Task/Slice0_Automation/simulator_configs/local.json"
```

سرور احراز هویت روشن، پورت 8084:

```bash
python3 app.py --host 127.0.0.1 --port 8084 --config "/home/amirreza/Desktop/Interview_Task/Slice0_Automation/simulator_configs/auth.json"
```

سرور timeout با مکث ۳ ثانیه، پورت 8085:

```bash
python3 app.py --host 127.0.0.1 --port 8085 --config "/home/amirreza/Desktop/Interview_Task/Slice0_Automation/simulator_configs/timeout.json"
```

اگر سرور قبلی همان پورت را گرفته، ابتدا آن را با Ctrl+C متوقف کن. برای تغییر آدرس‌ها می‌توانی متغیرهای محیطی COM_BASE_URL، COM_AUTH_BASE_URL و COM_TIMEOUT_BASE_URL را تنظیم کنی.

## ۳. اولین اجرا: فقط Feature موفقیت BA

در ترمینال PyCharm:

```bash
python -m pytest steps/test_02_ba_success.py -v
```

این دستور هر دو تست‌کیس داخل `features/TS_S0_002_ba_success.feature` را اجرا می‌کند. pytest فایل `.feature` را مستقیم به عنوان مسیر ورودی دریافت نمی‌کند؛ فایل متناظر در steps را انتخاب می‌کنی.

فقط یک کیس مشخص از همان Feature:

```bash
python -m pytest steps/test_02_ba_success.py -k tcs000202 -v
```

نام قابل انتخاب از عنوان Scenario ساخته می‌شود. برای دیدن نام‌ها بدون ارسال درخواست به محصول، خودت می‌توانی `python -m pytest --collect-only -q` اجرا کنی.

## ۴. اجرای بقیهٔ کیس‌ها

```bash
python -m pytest -m smoke -v
python -m pytest steps/test_10_ab_and_zero.py -v
python -m pytest -m validation -v
python -m pytest -m "not auth and not timeout" -v
python -m pytest -v
```

دستور آخر همهٔ ۶۱ کیس با ۳۱۲ مثالشان را از یک مسیر BDD اجرا می‌کند. کیس‌های API به سرورهای محلی موجود نیاز دارند. ۳۱۲ تعداد مثال‌های تعریف‌شده است؛ تعداد اجرای واقعی را از گزارش همان اجرا بخوان. هر ردیف Examples نتیجهٔ مستقل می‌گیرد.

اجرای موازی با `-n` یا چند Runner روی یک سرور مناسب این مجموعه نیست؛ default-mode و last-request وضعیت مشترک دارند. خود تست هم‌زمانی در Feature 012 دو درخواست مشخص را کنترل می‌کند. سرور را هم‌زمان با Postman تغییر نده.

## ۵. Allure

از `allure-pytest` و decoratorهای `@allure.step` برای ثبت Given / When / Then استفاده می‌شود. adapter جداگانهٔ `allure-pytest-bdd` لازم نیست. نام کیس و شناسهٔ سناریو از Excel می‌آید و گام‌ها و شواهد داخل نتیجه ثبت می‌شوند.

Allure Report 3 در package.json است. در یک سیستم تازه برای نصب آن `npm ci` بزن. برای یک اجرای مستقل و باز کردن گزارش:

```bash
npx allure run --open -- python -m pytest steps/test_02_ba_success.py -v
```

برای کل مجموعه:

```bash
npx allure run --open -- python -m pytest -v
```

اگر تست‌ها را قبلاً اجرا کرده‌ای، از نتیجه‌های ذخیره‌شده گزارش بگیر:

```bash
npx allure generate allure-results
npx allure open
```

نتایج قدیمی در allure-results ممکن است با اجرای جدید مخلوط شوند؛ برای اجرای مستقل از allure run استفاده کن. گزارش موفقیت آماده‌ای در پروژه نیست. توکن و شماره مشترک در ضمیمه‌های JSON پوشانده می‌شوند.

## ۶. معنی شکست اعتبارسنجی

مبنای SIM رفتار مستند شبیه‌ساز است و مبنای QA قواعد اعتبارسنجی مورد توافق در سند نسخهٔ ۲.۲ است. شبیه‌ساز فعلی ممکن است در مسیرهای عادی مبلغ منفی یا null ضروری را قبول کند. طبق انتظار جدید، در ZERO_S مبلغ ورودی می‌تواند مثبت یا منفی باشد؛ خروجی باید S با مبلغ‌های پرداخت و قابل‌پرداخت صفر و abCharged=false باشد. تست‌ها باید همین تفاوت را نشان بدهند؛ skip، xfail یا اصلاح سورس شبیه‌ساز برای سبز شدن مصنوعی نداریم.

پاسخ عادی F با کد 5001، خطای 500، احراز هویت 401 یا آدرس اشتباه 404، اثبات اعتبارسنجی payload نیست. رد معتبر باید اطلاعات صریح خطا داشته باشد و S/I گزارش نکند. رد شدن به‌تنهایی ثابت نمی‌کند کدام فیلد علت بوده است؛ متن خطا و درخواست را هم بازبینی کن.

نسخهٔ مجاز داخل JSON رشتهٔ `"3.0"` است. صفر بودن paidAmount ورودی AB با abPayableAmount مثبت مجاز است؛ AB_S بعداً پرداخت را شبیه‌سازی می‌کند. مبلغ صفر در BA/AB عادی هنوز باید رد شود. در ZERO_S، ورودی مثبت و منفی جداگانه ارسال می‌شوند و موفقیت با مبلغ‌های خروجی صفر انتظار می‌رود. صفر در اجزای استفاده‌نشدهٔ یک پرداخت معتبر، خطا نیست.

برای فاصلهٔ ابتدایی mode از query استفاده شده؛ Requests هدر فاصله‌دار را قبل از HTTP رد می‌کند. این تست ادعای ارسال چنین هدر نامعتبری ندارد. برای مبلغ بسیار بزرگ یا اعشاری، حفظ دقیق مقدار یا رد همراه توضیح انتظار می‌رود؛ بدون قرارداد، محدودیت عددی اختراع نشده است.

## ۷. Postman و مسیر خواندن کد

کدها را خودت طبق [راهنمای Postman](docs/POSTMAN_GUIDE.md) در Collection و Request قرار بده. نتیجهٔ Postman خودکار وارد Excel یا Allure نمی‌شود.

اول [Feature موفقیت BA](features/TS_S0_002_ba_success.feature) را بخوان، بعد [گام‌های مشترک](steps/conftest.py)، سپس [راهنمای خواندن کد](docs/HOW_TO_READ_CODE_FA.md) و [راهنمای BDD](docs/BDD_GUIDE_FA.md).

مرجع‌های فنی: [pytest-bdd](https://pytest-bdd.readthedocs.io/en/stable/)، [Allure steps](https://allurereport.org/docs/pytest-reference/#test-steps)، [Requests timeouts](https://requests.readthedocs.io/en/stable/user/quickstart/#timeouts).

## اصلاح Broken و انتظار ZERO_S

۴۱ Broken اجرای بررسی‌شده از قالب عددی `:d` در عنوان گام Allure بود و اصلاح شد. تبدیل عددی در parser گام BDD حفظ شده است. همهٔ ۷۴ گام، بالای تعریف خود، شناسهٔ کیس‌های استفاده‌کننده را دارند.

برای انتخاب فقط تست‌های ZERO_S، خودت اجرا کن:

```bash
python -m pytest -m zero -v
```

برای قرار دادن کدهای Postman، از `postman_scripts/START_HERE_FA.txt` شروع کن. گزارش‌های قبلی شواهد اجرای قدیمی‌اند و با تغییر کد عوض نمی‌شوند.

## مرجع اسناد نسخهٔ ۲٫۲

نسخهٔ فارسی و انگلیسی پلن، سناریوها، کیس‌ها و نتایج در ../Deliverables/outputs/slice0_latest_v2_2 قرار دارد. در Actual Result فقط مشاهده نوشته شده و نتیجهٔ تست در ستون Status است. نسخهٔ متنی runtime در تنظیمات قدیمی ممکن است ۲٫۱ بماند؛ در این بازنگری هیچ کد اجرایی تست تغییر نکرده است.
