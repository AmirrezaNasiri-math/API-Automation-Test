
# راهنمای BDD در این پروژه

## ارتباط سند با کد

| سند | پروژه |
|---|---|
| یک سناریوی سند، مثل TS-S0-002 | یک فایل Feature |
| یک تست‌کیس، مثل TC-S0-002-02 | یک Scenario یا Scenario Outline داخل همان فایل |
| ورودی‌های مختلف همان کیس | ردیف‌های Examples |
| مراحل آماده‌سازی | Given و Andهای بعد از آن |
| عمل مورد آزمون | When |
| انتظارهای قابل بررسی | Then و Andهای بعد از آن |

در مجموع ۱۲ Feature، ۶۱ کیس و ۳۱۲ حالت تعریف‌شده داریم. BDD بخشی جدا کنار مجموعهٔ قبلی نیست؛ کل مجموعه از همین مسیر اجرا می‌شود. نام Featureها دقیقاً با شناسه و عنوان سناریوهای سند نسخهٔ ۲.۲ ارتباط دارد.

## یک مثال ساده

```gherkin
Scenario: TC-S0-003-02 - Bank failure after payment success: keep the original bank payment data
  Given a valid "ba" order
  And the input payment status is successful
  When I send the order in "F" mode
  Then the service result is "F" with code "5001"
  And the effective simulator mode is "F"
  And the bank payment data stays the same
  And response field "paymentDetails.paidAmount" equals JSON 99000
```

یعنی سفارش BA معتبر آماده می‌کنیم که پرداختش موفق است. آن را با حالت F می‌فرستیم. انتظار داریم اجرای سرویس ناموفق باشد و موفق بودن پرداخت، نتیجهٔ fulfillment را موفق نکند؛ اطلاعات پرداخت قبلی هم باید باقی بماند.

## Feature چطور به Python وصل است

در فایل `steps/test_03_ba_failure.py`:

```python
scenarios("../features/TS_S0_003_ba_failure.feature")
```

این خط تمام کیس‌های همان Feature را به pytest معرفی می‌کند. تابع تست دستی و تکراری برای هر کیس نمی‌نویسیم. گام‌های مشترک در `steps/conftest.py` و گام‌های مخصوص، داخل فایل همان گروه هستند.

مثلاً گام ارسال:

```python
@when(parsers.parse('I send the order in "{mode}" mode'), target_fixture="response")
@allure.step("When I send the order in {mode} mode")
def send_order(api_session, server_url, payload, mode):
    return send_fu(api_session, server_url, payload, mode=mode)
```

`mode` از متن Feature می‌آید. `payload` نتیجهٔ گام Given است. `api_session` از fixture ساخته می‌شود. `target_fixture="response"` پاسخ را با نام response به گام Then می‌دهد. Then جداگانه assert انجام می‌دهد؛ کد پایتون تمام مراحل را در یک تابع مخفی اجرا نمی‌کند.

## Outline و Examples

در کیس نسخه، برای ورودی‌های مختلف یک Outline داریم. مقدارهای جدول به شکل JSON نوشته شده‌اند؛ `"3"` رشته است، `3.0` عدد است و `true` بولین. `"   "` سه فاصلهٔ داخل رشته را حفظ می‌کند. گام Given مقدار JSON را می‌خواند و همان را در payload قرار می‌دهد.

هر ردیف مستقل است و Given دوباره payload تازه می‌سازد. فیلدهای نامعتبر در یک payload با هم جمع نمی‌شوند. استثنای آگاهانه، کیس‌های ناسازگاری مالی هستند که چند مقدار مرتبط را برای ساخت همان ناسازگاری تغییر می‌دهند.

## شناسه‌ها و گزارش

تگ `@TC_S0_003_02` در Feature با hook کوچک `pytest_bdd_apply_tag` به marker کیس `TC-S0-003-02` تبدیل می‌شود. fixture گزارش، متن همان کیس را از catalog می‌خواند. ارتباط همهٔ کیس‌ها در `docs/traceability.csv` آمده است. تگ‌های smoke، validation، auth و timeout برای انتخاب گروه‌ها هستند.

گام‌های Python با `@allure.step` در گزارش دیده می‌شوند. از همان allure-pytest استفاده می‌کنیم و adapter اختصاصی Gherkin نصب نمی‌کنیم. فایل‌های JSON درخواست/پاسخ هم ضمیمه می‌شوند. این‌ها تنها پس از اجرای واقعی تو نتیجهٔ معتبر دارند.

## اجرای یک Feature یا یک کیس

پس از نصب requirements.txt و روشن شدن سرور مورد نیاز:

```bash
python -m pytest steps/test_03_ba_failure.py -v
python -m pytest steps/test_03_ba_failure.py -k tcs000302 -v
python -m pytest -v
```

pytest فایل `.feature` را مستقیم اجرا نمی‌کند؛ فایل اتصال متناظر در steps را انتخاب کن. برای انتخاب یک کیس Outline، دستور -k همهٔ Examples همان کیس را انتخاب می‌کند.

در PyCharm می‌توانی روی فایل متناظر در steps راست‌کلیک و Run pytest بزنی. اگر runner روی unittest یا اجرای معمولی Python بود، Default test runner را pytest بگذار. نمایش رنگی Feature به پشتیبانی Gherkin در نسخه و افزونه‌های IDE وابسته است؛ اجرای ترمینال به آن وابسته نیست.

مجموعه را موازی اجرا نکن؛ default-mode و last-request مشترک‌اند. دستور روشن کردن سه سرور و روش گزارش‌گیری در README آمده است.

مرجع: [pytest-bdd](https://pytest-bdd.readthedocs.io/en/stable/).
