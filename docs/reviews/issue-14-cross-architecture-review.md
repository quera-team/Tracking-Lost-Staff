# بازبینی یکپارچگی معماری — ایشوی ۱۴

> **یادداشت مرجع:** این فایل شواهد بازبینی است و مشخصات فعال نیست. قواعد فعال در `docs/architecture/` و تصمیم‌های باز در [decision-register.md](../architecture/decision-register.md) نگهداری می‌شوند. طرح‌های تاریخی به [docs/archive/](../archive/README.md) منتقل شده‌اند.

## ۱. خلاصهٔ اجرایی

چهار طرح دادهٔ موجود روی تفکیک گزارش راننده از وسیلهٔ فیزیکی هم‌سو هستند، اما دربارهٔ نحوهٔ شناسایی وسیله، اعمال قیود در PostgreSQL، مالکیت پس از واگذاری یا خاتمه و قرارداد بازیابی نتیجهٔ تحویل اختلاف دارند. اتصال مستقیم API پیشنهادی به هر طرح، بدون تعیین این موارد، می‌تواند به رزرو دوگانهٔ یک شیء، تحویل بدون رسید قابل بازیابی یا افشای جزئیات داخلی منجر شود. این پیامدها سناریوهای طراحی‌اند و در سامانهٔ اجراشده مشاهده نشده‌اند.

اولویت تصمیم‌گیری با هویت وسیله و حفاظت رزرو، سیاست مالکیت و رسید پس از تحویل، تراکنش تحویل و مرز دادهٔ مسافر و AI است. پس از تعیین این موارد، تیم می‌تواند نگاشت وضعیت‌ها، DTOها و آزمون‌های پذیرش مشترک را تثبیت کند. این گزارش برای بازبینی انسانی و تصویب تیم ارائه می‌شود.

## ۲. دامنه و منابع بازبینی

مبنای محلی، commit ‏`982c0a6e737fd1eeb42a9088440b470b757dbdfc` در worktree اختصاصی با HEAD جداشده و هم‌تراز با شاخهٔ محلی ایشوی ۱۴ بود. منابع GitHub برای دامنهٔ ایشوها و مشاهدهٔ پیش‌نویس باز #18 به‌صورت خواندنی بررسی شدند. چهار طرح زیر مستقل بررسی شده‌اند. برچسب‌های «پایه»، «۱۶جدولی»، «V3» و «فاز ۰۸» در ادامه فقط به همین منابع اشاره می‌کنند.

| منبع | مستند و بخش |
|---|---|
| ۴+۱، جریان عمومی و مرز تیم‌ها | [README.md](../../README.md)، §§۲ تا ۹، و [senario.md](../archive/architecture/senario.md)، بخش Actors و جریان اصلی |
| قرارداد عمومی و قواعد | [api-contracts.md](../architecture/api-contracts.md)، هر پنج بخش؛ [business-rules.md](../architecture/business-rules.md)، هفت بخش؛ [domain-model.md](../architecture/domain-model.md)، کلیدها، کاردینالیتی، مالکیت و چرخه‌ها؛ [architecture-decisions.md](../architecture/architecture-decisions.md)، ADR-001 تا ADR-010 و تصمیم‌های باز |
| طرح پایه | [database-design.md](../architecture/database-design.md)، مدل Async، enum، قیود، قفل و مهاجرت به همراه مدل دامنه |
| طرح ۱۶جدولی | [database_schema.md](../archive/architecture/database_schema.md)، Tables و Relationships، با تطبیق برچسب‌های [ERD.svg](../archive/architecture/ERD.svg) برای ستون‌هایی که در Markdown ناقص‌اند |
| V3 ساقی | [ERD-v3.dbml](../archive/architecture/database-design-and-flow-saghi/ERD-v3.dbml)، جداول، Ref و قواعد سرویس؛ [ERD-v3-guards.sql](../archive/architecture/database-design-and-flow-saghi/ERD-v3-guards.sql)، ایندکس‌ها و تریگرها؛ [Lost-Item-Flow-Review.html](../archive/architecture/database-design-and-flow-saghi/Lost-Item-Flow-Review.html)، ۵۰ فریم، ۱۴ اصلاح، ۱۹ مرحله، فرهنگ داده و معیارها. نسخه‌های تعبیه‌شدهٔ DBML و SQL با فایل‌های مستقل پس از یکسان‌سازی پایان سطر برابرند |
| فاز ۰۸ فاطمه | [README](../archive/architecture/Data-base-final-fatemeh/README.md)، [DBML](../archive/architecture/Data-base-final-fatemeh/ERD.dbml)، [ERD متنی](../archive/architecture/Data-base-final-fatemeh/erd.md)، [ERD تصویری](../archive/architecture/Data-base-final-fatemeh/Phase_08_ERD_Full.png)، [فرهنگ داده](../archive/architecture/Data-base-final-fatemeh/data-dictionary.md) و [قواعد](../archive/architecture/Data-base-final-fatemeh/business-rules.md)، به‌ویژه وضعیت‌ها، خاتمه و کنترل هر جدول |
| آزمون، امنیت و ساختار واقعی | [testing-strategy.md](../architecture/testing-strategy.md)، همهٔ بخش‌ها؛ [CI](../../.github/workflows/ci.yml)؛ [backend/main.py](../../backend/main.py) و [pyproject.toml](../../backend/pyproject.toml). بک‌اند ورودی نمونه و فرانت‌اند فقط راهنمای ماژول دارد. router، مدل ORM، migration، OpenAPI اجرایی، رابط React و فایل آزمون در snapshot یافت نشد |
| دستورالعمل‌ها | [AGENTS.md](../../AGENTS.md)، [backend/AGENTS.md](../../backend/AGENTS.md)، [frontend/AGENTS.md](../../frontend/AGENTS.md)، [سیاست عامل](../development/ai-agent-policy.md)، [استاندارد کد](../development/coding-standards.md) و [Gitflow](../../.github/GITFLOW.md) |

پوشهٔ قدیمی `docs/architecture/database-design-proposal-fatemeh/` که در شرح #11 نام برده شده، با commit ‏`2942f95` به‌عنوان مستند منسوخ حذف شده است. فاز ۰۸ در snapshot حاضر جداگانه بررسی شد. PDF اصلی صورت پروژه و فایل مستقل طراحی Figma در snapshot نبودند. از صفحات/فریم‌های ارجاع‌شده در HTML برای ردیابی استفاده شد. قیود مبتنی بر Note با DDL قابل اجرا و DDL موجود با قید اعمال‌شده در محیط یکسان فرض نشده‌اند. تحلیل ایستا بود و هیچ SQL یا آزمون اجرایی اجرا نشد.

## ۳. ماتریس سازگاری معماری

| موضوع | پایه | ۱۶جدولی | V3 | فاز ۰۸ | دلالت یکپارچگی |
|---|---|---|---|---|---|
| هویت و نام | UUID، email، Case/FoundItem/DriverReport | bigint برای موجودیت‌های اصلی، username، items/driver_reports؛ UUID برای نشست/درخواست/کلید مشتری | UUID، username، found_items/found_item_reports | UUID، username، found_items/driver_reports | قرارداد UUID/email و تفکیک شناسه از کد نمایش نیاز به نگاشت دارد |
| سفر و پرونده | سفر اختیاری؛ تطابق مالک در سرویس و FK مرکب اختیاری | trip_id و owner_id در ERD؛ passenger_id مستقل روی cases نمایش داده نشده | سفر الزامی و FK مرکب مالک | سفر الزامی و FK مرکب مالک | بدنه و محدودهٔ احراز مالک باید صریح شود |
| تخصیص | اشاره‌گر جاری و تاریخچه؛ شاخص جزئی پیشنهادی روی released_at | owner_id و رویداد new_owner_id؛ جدول دورهٔ تخصیص دیده نمی‌شود | اشاره‌گر جاری، ended_at، شاخص و کنترل تعویقی تطابق | اشاره‌گر جاری یا آخرین مسئول، ended_at؛ شاخص جزئی در Note | تفکیک جاری از آخرین مسئول، به‌ویژه پس از بسته‌شدن |
| گزارش و وسیله | گزارش می‌تواند بدون وسیله ثبت و سپس لینک شود | item_id روی گزارش و merged_into روی وسیله | FK اجباری به وسیله، ادغام ریشه و بررسی هویت | FK اجباری به وسیلهٔ اولیه، alias و item_events | link-only با ادغام دو ریشه و چرخهٔ ثبت یکسان نیست |
| رزرو و تاریخچه | وضعیت ذخیره‌شدهٔ وسیله؛ یکتایی ACTIVE روی وسیله و محافظت پیشنهادی از تاریخچه | status در رزرو و ارتباط با item؛ قید جزئی و سیاست نگهداشت نشان داده نشده | وضعیت ذخیره‌شده؛ ACTIVE یکتا برای وسیله و پرونده؛ deliveries و تریگر تاریخچه | وضعیت محاسباتی؛ ACTIVE/DELIVERED یکتا برای ریشه و ACTIVE برای پرونده به‌عنوان پیشنهاد MVP در Note | دامنهٔ قید و تثبیت هویت فیزیکی جداگانه تعیین شوند |
| تحویل | فیلدهای رزرو/وسیله و تراکنش سرویس | ended_at/ended_by و outcome؛ قرارداد کامل تحویل مشخص نیست | deliveries مستقل با FK مرکب و یکتایی رزرو/پرونده/وسیله؛ رزرو COMPLETED | فیلدهای تحویل در رزرو؛ DELIVERED | پیام، رسید، پایان تخصیص و تغییرات اصلی باید با هم ثبت شوند |
| پیام/AI و خلاصه | Message/ChatSummary؛ run مستقل در مدل دامنه تعریف نشده | model_runs با partial_text و summaries با کلید run_id | مدل اجرا و پیام ناقص جدا، نسخهٔ چت و نسل خلاصه | llm_runs و chat_summaries با source_hash و edit_version | نیاز به قرارداد lifecycle، انتشار، مشاهده و تکرار |
| دفتر درخواست | scope/actor/key با پاسخ اصلی | actor_id/request_id با result_ref | actor_id/request_id با ارجاع و احراز خواندن | actor/operation/key با payload حداقلی موفق | دامنه، مدت و شکل replay یکسان نیست |

| شمارهٔ چک‌لیست | نتیجهٔ بازبینی و ارجاع |
|---|---|
| ۱. نام موجودیت‌ها | ناهمسان؛ items، found_items، notes/internal_notes/case_internal_notes، درخواست‌ها و خلاصه‌ها. M1 |
| ۲. enumها | ناهمسان در نقش، حالت پرونده، رزرو، وسیله، پاسخ و خلاصه. H3، H5، H7، M2 و §۹ |
| ۳. شناسه‌ها | bigint/UUID، کد پیگیری و دامنهٔ شناسهٔ پیام نیاز به نگاشت دارند. H3، H6، M1 |
| ۴. انطباق schema با DB | ورودی معتبر API در بعضی طرح‌ها قابل ذخیره نیست و چند DTO تعریف کامل ندارند. H3، H4، M1 |
| ۵. مالکیت و مجوز | کنترل شیء هم‌سو است؛ استثناهای صف، کارشناس قبلی و رسید متعارض یا ناقص‌اند. C2، C4، H2، M3 |
| ۶. رزرو و قیود | قید مستقل PostgreSQL فقط با اجرای طرح و حل هویت ریشه کافی است؛ لغو باید رزرو مشخص را هدف بگیرد. C1، H4 |
| ۷. تاریخچه و transition | ثبت رویداد پذیرفته شده؛ الزام جفت‌شدن رخداد و تغییر و نمای عمومی کامل نشده‌اند. C3، H5 |
| ۸. AI و پایداری پیام | حفظ پیام پیش از فراخوانی هم‌سو است؛ شروع، لغو، بازیابی، نهایی‌سازی و نمایش ناقص‌اند. C4، H7، M2 |
| ۹. UX و endpoint | مسیر اصلی REST پوشش اولیه دارد؛ نسخه‌گذاری، تطبیق، خلاصه و بازیابی شکاف دارند. H4، H7، H8، M2–M3، §۸ |
| ۱۰. سناریوها | هر شش سناریوی README ردیابی شد؛ تطبیق همهٔ سناریوهای تکلیف به PDF و معیار نهایی وابسته است. §۱۰ و §۱۴ |

| ناوردای الزامی | نتیجهٔ مستند |
|---|---|
| حداکثر یک رزرو فعال برای هر وسیلهٔ فیزیکی | پایه و فاز ۰۸ قید پیشنهادی، V3 شاخص و guard برای شناسهٔ ریشه، ۱۶جدولی فقط رابطه. هویت فیزیکی، فراتر از یکتایی شناسه، باز است. C1 |
| حداکثر یک مسئول جاری | پایه و فاز ۰۸ شاخص پیشنهادی، V3 شاخص و تطابق تعویقی، ۱۶جدولی یک اشاره‌گر ولی دورهٔ تخصیص ندارد. C2 |
| چند گزارش برای یک وسیله | در هر چهار مدل رابطه ممکن است؛ سیاست تبدیل گزارش‌های جدا به ریشهٔ مشترک متفاوت است. C1، H4 |
| حفظ رزروهای تاریخی | پایه اجتناب از cascade را پیشنهاد می‌دهد، V3 حذف و تغییر رزرو پایانی را می‌بندد، فاز ۰۸ وضعیت‌های تاریخی دارد ولی حفاظت عملیاتی در DBML ثابت نیست، ۱۶جدولی قاعدهٔ نگهداشت ندارد. H5 |
| تحویل تراکنشی | قاعدهٔ صریح ۴+۱ و اسناد پایه و V3؛ فاز ۰۸ فیلدهای لازم و بستن مسئولیت را توصیف می‌کند. آزمون اجرایی یا مرز پیاده‌شده در دسترس نبود. C3 |
| لغو تکراری روی رزرو جدید اثر نمی‌گذارد | API و V3 هدف را reservation_id می‌گیرند و قواعد پایه وضعیت ACTIVE را پیش‌شرط می‌دانند؛ مدل ۱۶جدولی رفتار retry را مشخص نمی‌کند. H4، H6 |
| عدم افشای یادداشت به مسافر و AI | اصل در قواعد و هر دو طرح جدید صریح است؛ گذرگاه‌های فرعی مانند event، receipt و summary نیاز به قرارداد و آزمون دارند. C4 |
| بقای پیام مسافر پس از شکست AI | README، قواعد و جریان V3 ثبت پیش از تماس را می‌خواهند؛ ردیف جداگانهٔ اجرا در سه ERD امکان را فراهم می‌کند، مرز اجرایی و بازیابی اثبات نشده‌اند. H7 |

## ۴. یافته‌های بحرانی

### C1 — CRITICAL — هویت وسیله و رزرو هم‌زمان

- **شاهد و شکاف** — [قواعد پایه](../architecture/business-rules.md#reservation-concurrency)، بند ۱، قید ACTIVE بر وسیلهٔ فیزیکی را الزام می‌کند. [ERD.svg](../archive/architecture/ERD.svg)، items/reservations، قید شرطی را نشان نمی‌دهد. [DBML فاز ۰۸](../archive/architecture/Data-base-final-fatemeh/ERD.dbml)، found_items/reservations، آن را در Note برای ریشه بیان می‌کند. [guardهای V3](../archive/architecture/database-design-and-flow-saghi/ERD-v3-guards.sql)، one_active_item و lf_reservation_guard، روی UUID ریشه اثر دارند. [جریان V3](../archive/architecture/database-design-and-flow-saghi/Lost-Item-Flow-Review.html#step-13) ادغام دو ریشهٔ رزروشده را رد می‌کند؛ قرارداد API فقط اتصال گزارش‌های بدون تعارض به یک وسیله را دارد.
- **شکست محتمل** — F-71 و F-82 پیش از تشخیص شباهت دو UUID می‌گیرند. دو رزرو، هر یک روی یک ریشهٔ ظاهراً معتبر، می‌توانند از یکتایی هر شناسه عبور کنند. این ریسک به تصمیم هویت قبل از رزرو وابسته است.
- **اصلاح و سطح اثر** — قید PostgreSQL را روی ریشهٔ رزروشونده اعمال کنید. در همان تراکنش، ریشه و وضعیت بررسی هویت را زیر قفل دوباره بخوانید؛ ثبت/اصلاح گزارش و تشخیص تکراری را با رزرو هماهنگ کنید. برای تعارض دو رزرو فعال، نتیجه و فرایند رسیدگی را تعیین کنید. موجودیت‌ها FoundItem، DriverReport، Reservation؛ مسیرها `POST /support/cases/{case_id}/reservations` و `POST /support/found-items/{item_id}/driver-reports:merge`، با پیشوند /api/v1.
- **آزمون لازم** — دو اتصال مستقل، دو کد یک شیء و F-93 مستقل؛ هر دو کد به یک وضعیت برسند، حداکثر یک رزرو و پیام موفقیت ثبت شود، رزرو alias/ابهام رد شود و ادغام ناموفق تاریخچه را تغییر ندهد.

### C2 — CRITICAL — مرجع مالکیت و مجوز زمان ثبت

- **شاهد و شکاف** — [قواعد پایه، Case ownership](../architecture/business-rules.md#case-ownership)، بندهای ۱ تا ۴، تطابق مالک جاری و دورهٔ باز و سلب فوری دسترسی را می‌خواهد. [ERD.svg](../archive/architecture/ERD.svg)، cases و case_events، فقط اشاره‌گر و تاریخچهٔ رویداد دارد. [DBML فاز ۰۸](../archive/architecture/Data-base-final-fatemeh/ERD.dbml)، cases، مقدار جاری یا آخرین مسئول هنگام بستن را مجاز توصیف می‌کند. در [V3](../archive/architecture/database-design-and-flow-saghi/ERD-v3.dbml)، ck_cases_3 و قواعد سرویس، اشاره‌گر فقط در IN_PROGRESS معنا دارد و lf_consistency در [SQL مکمل](../archive/architecture/database-design-and-flow-saghi/ERD-v3-guards.sql) تطابق با دورهٔ باز را کنترل می‌کند. API مجوز را به مالک جاری می‌بندد. این تفاوت قراردادی تأیید شده است.
- **شکست محتمل** — انتقال از A به B میان اعتبارسنجی اولیه و نوشتن رخ می‌دهد. چک بدون قفل یا اشاره‌گر قدیمی می‌گذارد A لغو، پیام یا تحویل را ثبت کند؛ نگه داشتن A پس از بستن نیز می‌تواند به عنوان مالکیت جاری تفسیر شود.
- **اصلاح و سطح اثر** — قید یک دورهٔ باز، تطابق با اشاره‌گر و بازخوانی مجوز زیر قفل مشترک پرونده را الزام کنید. آخرین عامل را از تاریخچه بخوانید. ترتیب lock را در تمام فرمان‌ها و مسیر replay مشترک مستند کنید. موجودیت‌ها Case، CaseAssignment، CaseEvent و Reservation؛ مسیرهای claim، transfer، notes، messages، reserve/cancel/deliver و PATCH پرونده.
- **آزمون لازم** — claim هم‌زمان با یک برنده؛ انتقال هم‌زمان با هر نوشتن محدود، پایان دوره هنگام بستن، تلاش عامل قبلی بعد از commit و تزریق خطا بین بستن دورهٔ A و ایجاد دورهٔ B. اشاره‌گر، دوره‌ها و رویدادها را در PostgreSQL مقایسه کنید.

### C3 — CRITICAL — اتمی بودن تحویل و بازیابی پس از پایان مسئولیت

- **شاهد و شکاف** — [۴+۱ §۴.۵ و سناریوی ۶](../../README.md#45-delivery-transaction) و [قواعد Atomic delivery](../architecture/business-rules.md#atomic-delivery) commit واحد و replay می‌خواهند. [API، deliver و Idempotency contract](../architecture/api-contracts.md#3-endpoint-proposal) مالک جاری و بازگشت پاسخ اصلی شامل case و پیام را ذکر می‌کند. [V3، مرحلهٔ ۱۷](../archive/architecture/database-design-and-flow-saghi/Lost-Item-Flow-Review.html#step-17) مالک را تهی می‌کند و بازخوانی رسید را با مجوز خواندن مجاز می‌داند. `lf_consistency` وجود delivery و رخداد رزرو را کنترل می‌کند؛ وجود پیام تأیید، رویداد پرونده و رسید را در همان commit الزام نمی‌کند. [فاز ۰۸، خاتمهٔ پرونده و reservations](../archive/architecture/Data-base-final-fatemeh/business-rules.md) تحویل را در رزرو ذخیره می‌کند؛ طرح ۱۶جدولی فیلدهای عمومی پایان دارد.
- **شکست محتمل** — تحویل commit و پاسخ HTTP گم می‌شود. چک مالک جاری پیش از خواندن رسید retry مشروع را رد می‌کند؛ replay کل پاسخ بدون بررسی خواندن می‌تواند اطلاعات پرونده را افشا کند. اجرای ناقص از مسیر دیگری ممکن است تحویل را بدون پیام مسافر ثبت کند.
- **اصلاح و سطح اثر** — یک سرویس تراکنشی با نوشتن رزرو، وسیله، خاتمهٔ پرونده و تخصیص، رویداد، یک پیام سیستمی و رسید پایدار تعریف کنید. خواندن رسید همان عامل/فرمان پس از احراز هویت و بررسی مجوز محدود، مستقل از مجوز اجرای فرمان جدید تعریف شود. خروجی حداقلی و سیاست نگهداشت را تصویب کنید. موجودیت‌ها Reservation، FoundItem، Case، CaseAssignment، Delivery یا فیلدهای معادل، Message، CaseEvent و دفتر درخواست؛ `POST /support/reservations/{reservation_id}/deliver`.
- **آزمون لازم** — خطا بعد از هر نوشتن، رقابت لغو/تحویل، قطع پاسخ پس از commit، restart و replay بدون مالک جاری؛ فقط یک تحویل، یک پیام و یک رسید. حساب دیگر، کلید با ورودی متفاوت و فرمان جدید پس از خاتمه رد شوند.

### C4 — CRITICAL — حریم خصوصی در نماهای عمومی و ورودی AI

- **شاهد و شکاف** — [Passenger isolation and privacy](../architecture/business-rules.md#passenger-isolation-and-privacy)، [Domain Model، Privacy boundary](../architecture/domain-model.md#7-privacy-boundary) و [API، Common schemas](../architecture/api-contracts.md#2-common-schemas) اصل منع افشا را دارند. API نوع CaseEventPublic را کامل تعریف نمی‌کند و Reservation فیلد cancellation_reason را مشروط به دیدپذیری می‌گذارد؛ [V3، مرحلهٔ ۱۶](../archive/architecture/database-design-and-flow-saghi/Lost-Item-Flow-Review.html#step-16) دلیل را خصوصی می‌داند. ERD ۱۶جدولی اطلاعات drivers.mobile و private_mark دارد؛ V3 و فاز ۰۸ نشانهٔ خصوصی و جدول یادداشت جدا دارند. تعریف فهرست مجاز سر‌به‌سر برای محتوا، metadata، خطا و رسید غایب است.
- **شکست محتمل** — استفادهٔ مجدد از نمای پشتیبانی برای رویداد عمومی یا ساخت prompt از همهٔ payloadها، یادداشت، نشانه یا دلیل خصوصی را وارد چت، SSE، خلاصه یا replay می‌کند.
- **اصلاح و سطح اثر** — DTO مستقل مسافر، عامل و رسید و سازندهٔ AIContext فقط از فیلدهای مجاز تعریف شوند؛ منبع خلاصه فقط چت عمومی همان پرونده باشد. روش کنترل بازخوانی و استریم طولانی را یکسان کنید. موجودیت‌ها InternalNote، DriverReport/Driver، CaseEvent، Message، Reservation، ChatSummary و دفتر درخواست؛ مسیرهای notes، events، case detail، messages، ai-stream، cancel/deliver و رابط داخلی خلاصه.
- **آزمون لازم** — رشتهٔ نشانهٔ مصنوعی در یادداشت، گزارش، دلیل و metadata؛ غیبت آن در JSON، SSE، خطا، replay و ورودی fake مدل. با دو مسافر، عامل قبلی و عامل جاری، شناسهٔ همسایه و اتصال باز هنگام انتقال نیز آزموده شود.

## ۵. یافته‌های با اولویت بالا

### H1 — HIGH — قیدهای پیشنهادی در مسیر نصب قابل اثبات نیستند

- **شاهد و شکاف** — [database-design.md، Constraints and indexes و Migration and operations notes](../architecture/database-design.md) شاخص جزئی و Alembic را لازم می‌داند. [فاز ۰۸، ERD.dbml، messages/case_assignments/reservations](../archive/architecture/Data-base-final-fatemeh/ERD.dbml) شاخص‌های جزئی کلیدی را در Note می‌آورد. [V3، سطرهای ۱ تا ۱۰ SQL مکمل](../archive/architecture/database-design-and-flow-saghi/ERD-v3-guards.sql#L1) آن‌ها را جدا از DBML اعلام می‌کند. در ساختار واقعی، migration و PostgreSQL در CI یافت نشدند. شاخص جزئی یک شاخص یکتای عادی نیست.
- **شکست و اصلاح** — نصب صرفاً از روی DBML می‌تواند رزرو/تخصیص هم‌زمان را بپذیرد یا با یکتایی غیرشرطی سابقهٔ معتبر را ببندد. مالک migration و فهرست قیود الزامی برای طرح منتخب تعیین شود و gate نصب از صفر و ارتقا با دادهٔ موجود را پس از تصویب بسنجند.
- **دامنه و آزمون** — CaseAssignment، Reservation، Message/ModelRun؛ claim/transfer، reserve و ai-stream. در PostgreSQL تعریف واقعی شاخص‌ها و شروط را بررسی کنید؛ درج هم‌زمان دو فعال رد و چند دورهٔ بسته/رزرو تاریخی پذیرفته شود. آزمون API همراه با کنترل ردیف نهایی.

### H2 — HIGH — دسترسی صف، عامل قبلی و پروندهٔ بسته

- **شاهد و شکاف** — [API، Authentication and authorization](../architecture/api-contracts.md#6-authentication-and-authorization) فقط صف/claim را استثنا و POST notes را مختص مالک می‌داند؛ [قواعد Case ownership](../architecture/business-rules.md#case-ownership) از دست رفتن دسترسی عامل قبلی را صریح می‌کند. [V3 مرحلهٔ ۱۵ و فریم ۳۱](../archive/architecture/database-design-and-flow-saghi/Lost-Item-Flow-Review.html#step-15) مشاهدهٔ سابقهٔ مجاز برای عامل قبلی را پیش‌بینی می‌کند؛ [فاز ۰۸، کنترل case_internal_notes](../archive/architecture/Data-base-final-fatemeh/business-rules.md#case_internal_notes) نوشتن توسط هر دو کارشناس مجاز را مطرح می‌کند، بدون تعریف اینکه کارشناس قبلی نیز مجاز است. دامنهٔ خواندن پشتیبانی و جزئیات بسته روشن نیست.
- **شکست و اصلاح** — عامل قبلی همهٔ چت را می‌بیند یا صفحهٔ سابقه پس از انتقال/بستن از کار می‌افتد. برای صف، عامل قبلی، عامل جاری و پروندهٔ بسته ماتریس عملیات/فیلد تصویب کنید؛ پیش‌نویس شخصی را با محتوای تازهٔ پرونده یا حق نوشتن یکسان نگیرید.
- **دامنه و آزمون** — CaseAssignment، Case، InternalNote، Message؛ GET support/cases، GET case/detail/messages/events، POST notes و transfer. برای هر نقش و هر مرحله، نمایش حداقلی صف، دسترسی مستقیم به جزئیات، قطع استریم، ارسال یادداشت و حفظ پیش‌نویس جداگانه تست شود.

### H3 — HIGH — قرارداد ثبت پرونده و ورود با شکل داده یکسان نیست

- **شاهد و شکاف** — [API، Endpoint proposal و Common schemas](../architecture/api-contracts.md#3-endpoint-proposal) ورود با email، trip_id اختیاری و خروجی دارای priority، case_number و description دارد. [V3 جداول users، trips، cases](../archive/architecture/database-design-and-flow-saghi/ERD-v3.dbml) و [فاز ۰۸ همان جداول](../archive/architecture/Data-base-final-fatemeh/ERD.dbml) username، سفر و category_id اجباری، title و tracking_code دارند؛ V3 description دارد و فاز ۰۸ ستون description پرونده را نشان نمی‌دهد. priority در این دو طرح و ERD ۱۶جدولی دیده نمی‌شود. مدل پایه departed_at و سفر اختیاری دارد، دو طرح جدید started_at/ended_at دارند. [senario.md](../archive/architecture/senario.md) انتخاب سفر را پیش از ثبت می‌آورد.
- **شکست و اصلاح** — درخواست پذیرفته‌شدهٔ بدون trip در DB رد می‌شود، ورود seed با username کار نمی‌کند یا PATCH priority تغییری پایدار نمی‌دهد. دربارهٔ سفر، هویت ورود و اولویت تصمیم بگیرید؛ نگاشت صریح فیلدهای فرم و DTO، منشأ description و تفکیک زمانی و مالکیت سفر را تثبیت کنید. توضیح اولیه و اولین پیام در یک تراکنش و با منشأ روشن ثبت شوند.
- **دامنه و آزمون** — User، Trip، Case، ItemCategory، Message؛ POST auth/login، GET trips/{trip_id}، POST cases، PATCH support/cases. fixture مالک/غیرمالک، سفر غایب، دستهٔ OTHER، ثبت هم‌متن، و round-trip اولویت و کد پیگیری با DTO واقعی.

### H4 — HIGH — ورودی و چرخهٔ رزرو، لغو و تطبیق ناقص است

- **شاهد و شکاف** — [API، رزرو/لغو و ثبت گزارش](../architecture/api-contracts.md#3-endpoint-proposal) found_item_id و expires_at اختیاری، لغو با reservation_id و reason، و ثبت گزارش با reported_at/description/source_reference دارد. [V3، found_item_reports/reservations و مراحل ۱۱ تا ۱۶](../archive/architecture/database-design-and-flow-saghi/Lost-Item-Flow-Review.html#step-14) خودرو، دسته، مکان، زمان یافتن، نشانهٔ خصوصی، دلیل رزرو و بازبینی نسخهٔ چت/وسیله را می‌خواهد. [فاز ۰۸، reservations و driver_reports](../archive/architecture/Data-base-final-fatemeh/ERD.dbml) دلیل رزرو، وسیلهٔ اولیه، مکان و زمان یافتن و نشانه را اجباری می‌داند. هیچ‌یک از دو ERD جدید expiration را مدل نمی‌کنند. محدودیت یک رزرو فعال به ازای پرونده در V3 الزام و در فاز ۰۸ پیشنهاد MVP است؛ قید پایه فقط وسیله را الزام می‌کند.
- **شکست و اصلاح** — درخواست بدون دلیل اعتبار API می‌گیرد و در DB شکست می‌خورد؛ پیام اصلاحی درست پیش از تأیید نادیده می‌ماند؛ پیاده‌سازی مبتنی بر آزادسازی وسیله می‌تواند R2 را با لغو دیررس R1 آزاد کند. فیلدهای لازم، پیش‌شرط نسخه، مالک، تطبیق و سیاست انقضا را تصمیم‌گیری کنید. لغو فقط علیه `reservation_id` فعال زیر قفل اجرا شود؛ کلید قبلی همان نتیجه و کلید تازه برای R1 تعارض ثابت بدهد. عملیات link-only و ادغام ریشه را مستقل تعریف کنید.
- **دامنه و آزمون** — DriverReport، FoundItem، Match، Case، Reservation؛ POST driver-reports، found-items، merge، reserve و cancel. R1 را لغو و R2 را فعال کنید؛ replay با کلید قبلی و فرمان تازه علیه R1، R2 را تغییر ندهند. افزودن پیام یا تغییر نسخه پیش از تأیید، دادهٔ ناقص گزارش و رزرو دوم همان پرونده برای دو وسیله تست شوند.

### H5 — HIGH — انتقال وضعیت و تاریخچهٔ رویداد معادل نیستند

- **شاهد و شکاف** — [database-design.md، Enum proposals و Constraints](../architecture/database-design.md) فهرست اولیهٔ CaseEvent و درج تاریخچه را دارد. [V3، جداول case_events/reservation_events و lf_consistency](../archive/architecture/database-design-and-flow-saghi/ERD-v3-guards.sql#L66) رخدادهای رزرو را الزام و رویدادهای موجود را append-only می‌کند؛ جفت اجباری claim/transfer/closure با CaseEvent کنترل نمی‌شود. [فاز ۰۸، کنترل case_events/item_events/reservations](../archive/architecture/Data-base-final-fatemeh/business-rules.md) تاریخچه و ادغام را توصیف می‌کند؛ ساختار DBML حفاظت حذف/تغییر رزرو پایانی را نشان نمی‌دهد. [API، PATCH و events](../architecture/api-contracts.md#3-endpoint-proposal) status/priority و نمای عمومی دارد، اما close reason، نوع خاتمه و payload نوع‌دار را کامل نمی‌کند.
- **شکست و اصلاح** — پرونده بدون تحویل بسته می‌شود و رزرو فعال می‌ماند یا مسافر اعلان تحویل اشتباه می‌بیند. برای هر transition عامل مجاز، رخداد الزامی، payload عمومی/داخلی و اثر جانبی را ثبت کنید. بستن با/بدون رزرو را به فرمان تراکنشی دارای دلیل، پایان دوره و در صورت لزوم لغو همان رزرو وصل کنید. حذف و بازنویسی سابقهٔ پایانی محدود شود.
- **دامنه و آزمون** — CaseEvent، ItemEvent، ReservationEvent، Assignment، Message، Reservation؛ PATCH case، claim/transfer، cancel/deliver و GET events. مسیر بستن با/بدون رزرو، بستن در رقابت رزرو، رویداد بدون وضعیت و وضعیت بدون رویداد، لغو/تحویل هم‌زمان و عدم حذف/تغییر سابقه سنجیده شود.

### H6 — HIGH — تکرارپذیری و هویت فرمان در لایه‌ها متفاوت است

- **شاهد و شکاف** — [API، Idempotency contract و پیام‌ها](../architecture/api-contracts.md#4-idempotency-contract) دامنهٔ actor/operation و status/body اصلی یا برای پیام ۲۰۱ و ۲۰۰ در تکرار را تعریف می‌کند. [قواعد Duplicate messages](../architecture/business-rules.md#duplicate-messages-and-retries) کلید پیام را در پرونده و فرستنده یکتا می‌خواهد. [ERD.svg](../archive/architecture/ERD.svg)، requests، و [V3، requests/messages و قواعد سرویس](../archive/architecture/database-design-and-flow-saghi/ERD-v3.dbml) actor/request و ارجاع نتیجه دارند؛ [فاز ۰۸، messages/operation_requests](../archive/architecture/Data-base-final-fatemeh/ERD.dbml) کلید پیام در پرونده و پاسخ حداقلی موفق با دامنهٔ actor/operation/key دارد. ثبت گزارش تکرار را ذکر می‌کند، اما در فهرست الزامی کلید نیست؛ retry یادداشت در V3 پیش‌بینی شده، API POST notes کلید نمی‌خواهد.
- **شکست و اصلاح** — دو فرستنده یک client key دارند یا retry با کلید یکسان و هدف متفاوت نتیجهٔ نامربوط می‌گیرد. دامنه و نوع کلید هر مسیر، fingerprint شامل هدف و ورودی، کد دقیق replay، رفتار هم‌زمان/شکست، مدت، و استثنای مجاز رسید را منتشر کنید. در طرح‌های با کلید داخلی، ID مشتری را به ID فرمان سرور نگاشت کنید. قید actor تهی برای فرمان سیستمی در طرح پایه نیاز به نمایش پایدار یا قید متناسب دارد.
- **دامنه و آزمون** — Message، DriverReport، InternalNote، IdempotencyRecord/requests/operation_requests؛ create case، messages، notes، driver-reports و فرمان‌های support. کلید یکسان میان دو عامل/عملیات، متن برابر با کلید تازه، retry پس از restart/commit، تغییر هدف و رقابت دو retry با دو اتصال آزموده شوند.

### H7 — HIGH — مالکیت turn و مرز ثبت پیام با SSE کامل نشده است

- **شاهد و شکاف** — [۴+۱ §۴.۲–۴.۳](../../README.md#42-passenger-reporting-workflow)، [قواعد Duplicate messages](../architecture/business-rules.md#duplicate-messages-and-retries) و [API، messages/ai-stream](../architecture/api-contracts.md#3-endpoint-proposal) ثبت پیش از AI و توقف پس از claim را می‌خواهند. API فقط GET با turn اختیاری و چهار رویداد مختصر دارد. [V3، مرحلهٔ ۶ و one_live_reply](../archive/architecture/database-design-and-flow-saghi/Lost-Item-Flow-Review.html#step-6) اجرای فعال را به سؤال محدود می‌کند و دو اتصال، توقف دستی و retry را متمایز می‌داند؛ فاز ۰۸ [بخش messages/llm_runs](../archive/architecture/Data-base-final-fatemeh/business-rules.md#messages) یک AI فعال در پرونده و state اجرای متفاوت دارد. ERD ۱۶جدولی متن ناقص را در model_runs نگه می‌دارد؛ V3 آن را در messages.content می‌گذارد. حالت‌های عمومی Message، STREAMING/CANCELLED را تعریف نکرده‌اند.
- **شکست و اصلاح** — دو تب برای یک پیام دوبار تولید می‌کنند، آخرین token بعد از claim می‌رسد یا قطع شبکه پیام مسافر را در retry دو بار ثبت می‌کند. زمان commit پیام و ثبت/claim تلاش، اتصال خواندنی به turn مشخص، توقف دستی، سیاست disconnect/reconnect و آشتی replay یا snapshot را تعریف کنید. نهایی‌سازی با recheck اتمی مالکیت و run زنده انجام شود. برای restart چندپردازشی مالکیت/مهلت اجرا و برای تک‌پردازشی وضعیت تلاش رهاشده تعیین شود.
- **دامنه و آزمون** — Message، ModelRun/LLMRun، Case و CaseAssignment؛ POST messages، GET ai-stream، POST claim و رابط‌های غایب stop/retry. fake آفلاین با دو تب، چهار گفت‌وگوی مستقل، قطع قبل/وسط stream، restart، پایان هم‌زمان با claim و حفظ پیام مسافر و عدم انتشار متن ناقص.

### H8 — HIGH — سازگاری فهرست و جزئیات بعد از تغییر مشترک

- **شاهد و شکاف** — [۴+۱ §§۴.۱، ۸ و سناریوی ۵](../../README.md#8-non-functional-requirements) تغییر پیام/مسئول را تا دو ثانیه می‌خواهد؛ [ADR-007](../architecture/architecture-decisions.md#adr-007-rest-for-commandsqueries-sse-for-ai-streaming) push غیر AI را باز می‌گذارد. [V3 مرحلهٔ ۱۵ و ۱۹](../archive/architecture/database-design-and-flow-saghi/Lost-Item-Flow-Review.html#step-15) نسخه و ابطال فهرست را می‌خواهد؛ API CaseSummary و FoundItemSummary نسخهٔ قابل مقایسه یا سازوکار به‌روزرسانی مالکیت ندارند. راهنمای [فرانت‌اند، API and state](../../frontend/AGENTS.md#api-and-state) حفظ پیش‌نویس و کنار گذاشتن پاسخ دیررس را لازم می‌داند.
- **شکست و اصلاح** — پاسخ کند فهرست قبل از انتقال، مالک قدیم و دکمهٔ رزرو را بازمی‌گرداند. transport، نقطهٔ انتشار پس از commit، مرجع نسخه و آشتی فهرست/جزئیات را با سقف تأخیر تعیین کنید؛ تولید اعلان تضمین‌شده در صورت الزام نیاز به ثبت پایدار دارد.
- **دامنه و آزمون** — Case، FoundItem، Message، CaseEvent و Outbox مشروط؛ GET cases/support/cases/found-items/detail، transfer و messages. دو مرورگر، پاسخ عقب‌افتاده و فیلتر عوض‌شده، اتصال قطع و برگشته، حفظ draft، مشاهدهٔ وضعیت نهایی و سنجش SLA توافق‌شده.

## ۶. یافته‌های با اولویت متوسط

### M1 — MEDIUM — واژه‌نامه، شناسه و schemaهای عمومی ناقص

- **شاهد و شکاف** — [Domain Model، Entities and keys](../architecture/domain-model.md#3-entities-and-keys) UUID سراسری دارد؛ [ERD.svg](../archive/architecture/ERD.svg) Case/Item/Reservation با bigint و tracking_code یا code جدا دارد. [API، Common schemas و Endpoint proposal](../architecture/api-contracts.md#2-common-schemas) فقط برخی IDها و schemaها را کامل می‌کند؛ CaseDetail، TripSummary، UserPublic، Assignment، InternalNote و DriverReport در جدول استفاده شده‌اند. نام‌های جدول در §۳ و `released_at`/ `ended_at` و `body`/ `content` نیز متفاوت‌اند. تفاوت داخلی نام قابل نگاشت است.
- **شکست و اصلاح** — UI کد نمایشی F-71 را به فیلد UUID report_ids می‌دهد یا شناسهٔ عددی را با case_number اشتباه می‌گیرد. واژه‌نامهٔ نوع، namespace، optionality و مبدل‌های API/DB را با نمونه‌های مشخص منتشر کنید. شناسهٔ عمومی در صورت انتخاب طرح bigint به نگاشت یکتا و پایدار نیاز دارد.
- **دامنه و آزمون** — Case، Trip، Item، Report، Message و Assignment؛ GET case/detail، trips و found-items، merge و claim. snapshot schema، آزمون round-trip و رد نوع یا namespace نادرست.

### M2 — MEDIUM — چرخهٔ خلاصه و ویرایش انسان رابط عملیاتی ندارد

- **شاهد و شکاف** — [senario.md، Actors](../archive/architecture/senario.md) خلاصه برای پشتیبانی می‌خواهد. [V3 مرحلهٔ ۱۰](../archive/architecture/database-design-and-flow-saghi/Lost-Item-Flow-Review.html#step-10) نسخهٔ چت، summary_generation، متن ویرایش‌شده، STALE و سقف ۱۸۰ توکن با پیام سیستم دارد. [فاز ۰۸، chat_summaries/llm_runs](../archive/architecture/Data-base-final-fatemeh/business-rules.md#chat_summaries) تازگی مشتق از hash و کنترل input_tokens دارد، پایه status و through_message_id و ERD ۱۶جدولی تصمیم و revision در summaries دارند. API مسیر تولید، خواندن و بازبینی ندارد.
- **شکست و اصلاح** — نتیجهٔ دیررس، خلاصهٔ ویرایش‌شده را جایگزین می‌کند یا UX با قطع مدل از بررسی دستی بازمی‌ماند. فرمان‌های تولید و بازبینی با کنترل نسخه و منبع، وضعیت نمایشی و سیاست سقف ورودی را مشخص کنید؛ مجوز و allow-list مستقل لازم است.
- **دامنه و آزمون** — ChatSummary، ModelRun، Message؛ مسیرهای خلاصه تعریف نشده‌اند و GET cases/messages منبع کمکی است. دو اجرای نامرتب همراه ویرایش/پیام جدید، شکست مدل، مرز توکن، و حفظ کار دستی با fake تست شوند.

### M3 — MEDIUM — نشست، بازیابی نما و چرخهٔ داده‌های مرجع

- **شاهد و شکاف** — [۴+۱ §۵.۴](../../README.md#54-security-requirements) JWT و HTTPS، [API، auth/refresh و TripSummary](../architecture/api-contracts.md#3-endpoint-proposal) طرح refresh حل‌نشده، [ERD.svg](../archive/architecture/ERD.svg) sessions با jti/revoked_at، و [V3 مراحل ۲–۳](../archive/architecture/database-design-and-flow-saghi/Lost-Item-Flow-Review.html#step-2) خروج محلی بدون ابطال فوری سرور و بازیابی پیش‌نویس همان حساب را توصیف می‌کنند. API logout و رابط دادهٔ دسته/خودرو یا عملیات ورود منبع سفر را مشخص نکرده است. فاز ۰۸ جدول مستقل توکن ندارد.
- **شکست و اصلاح** — انقضای توکن هنگام ثبت یا تغییر حساب، بازیابی نامطمئن نتیجه یا اختلاط draft ایجاد می‌کند؛ فرم دسته/خودرو دادهٔ مرجع توافقی ندارد. قرارداد نشست و خروج، مسیر خواندن دادهٔ مرجع و روابط سفر/پرونده را با منبع و حداقل داده تعیین کنید.
- **دامنه و آزمون** — User، Session مشروط، Trip، Vehicle، Category و Case؛ login/refresh/me، GET trips/cases و رابط‌های غایب logout و دادهٔ مرجع. انقضا وسط stream/ارسال، تغییر حساب، بازیابی همان حساب، یک سفر با چند پرونده و فیلتر بر اساس مالک تست شوند.

### M4 — MEDIUM — طرح آزمون هنوز در CI برای سامانه قابل اجرا نیست

- **شاهد و شکاف** — [Testing Strategy، Test environments and gates](../architecture/testing-strategy.md#7-test-environments-and-gates) سه مسیر unit/API، migration و race می‌خواهد؛ [CI، python-quality](../../.github/workflows/ci.yml) lint/format و اجرای مشروط pytest دارد. بستهٔ backend فعلی ورودی نمونه است؛ تست، اجرای PostgreSQL، migration و کنترل قراردادی فرانت‌اند در snapshot دیده نشد.
- **شکست و اصلاح** — سبز بودن CI روی نمونه، قیود PostgreSQL و سازگاری API/UX را تضمین نمی‌کند. پس از تعیین طرح و مالک، suite آفلاین AI، PostgreSQL واقعی، migration و contract/UI را به معیار پذیرش وصل کنید؛ نبود آزمون یک الزام قابل ردیابی باشد.
- **دامنه و آزمون** — تمام موجودیت‌های مشترک؛ claim، reserve، cancel، deliver و ai-stream اولویت دارند. اجرای pipeline با دیتابیس تمیز و آزمون‌های race/failure، سازگاری schema و ممنوعیت تماس خارجی را ثبت کنید.

## ۷. یافته‌های با اولویت پایین

### L1 — LOW — شمارهٔ ADR بین دو منبع تغییر معنا می‌دهد

- **شاهد و شکاف** — [README §۷](../../README.md#7-architecture-decisions) ADR-003 را REST/SSE و ADR-007 را تحویل اتمی معرفی می‌کند؛ [architecture-decisions.md، ADR-003/007](../architecture/architecture-decisions.md#adr-003-separate-physical-item-from-driver-report) آن‌ها را تفکیک گزارش و REST/SSE می‌نامد و تحویل ADR-006 است.
- **شکست و اصلاح** — ارجاع شماره‌ای در PR به تصمیم نادرست می‌رسد. پس از توافق، یک شناسه و پیوند پایدار برای هر تصمیم منتشر و ۴+۱ را به آن متصل کنید.
- **دامنه و آزمون** — FoundItem/DriverReport، Reservation و Message؛ merge، deliver و ai-stream. کنترل مستندی تطابق عنوان و لینک ADRها با یک جدول ردیابی.

### L2 — LOW — نسخهٔ Markdown طرح ۱۶جدولی نوع و نام ستون را ناقص منتقل کرده است

- **شاهد و شکاف** — [database_schema.md، Tables و Legend](../archive/architecture/database_schema.md#tables)، از جمله cases، messages و reservations، مقدارهایی مانند bigint را در ستون نام و بدون نوع/نام کامل دارد. [ERD.svg](../archive/architecture/ERD.svg) نام‌های owner_id، sender_id و ended_by را نشان می‌دهد. تصویر فاز ۰۸ یک تصویر نمایشی است و قیود در DBML و یادداشت‌ها پراکنده‌اند.
- **شکست و اصلاح** — استفاده‌کنندهٔ مستند اشتباهاً مالک پرونده را با مسافر یا عامل پایان رزرو را با عامل ایجاد یکی می‌گیرد. برای نسخهٔ منتخب فرهنگ داده و نمودار از منبع واحد با کلید، nullability و وضعیت قیود تولید شوند.
- **دامنه و آزمون** — Case، Message، Reservation؛ GET cases/messages و cancel/deliver. اعتبارسنجی مستندی نمونهٔ PK/FK/nullable و سازگاری نمایش با مرجع منتخب.

## ۸. رابط‌ها و موجودیت‌های ناقص

مسیرهای زیر بر اساس جدول قرارداد فعلی بررسی شده‌اند. مسیرهای موجود همگی با پیشوند `/api/v1` هستند. برای نیازهای بدون مسیر، نام عملیات بیان شده تا تصمیم تیم به نام‌گذاری تازه مقید نشود.

| جریان و شاهد | پوشش API/رابط فعلی | شکاف رابط یا داده و معیار پذیرش |
|---|---|---|
| مسافر، بازگشت از سفر و گزارش یک وسیلهٔ دیگر (HTML #step-3/4، README §۴.۲) | login، GET trips، POST/GET cases | DTO سفر و پروندهٔ مرتبط، فیلتر سفر، دسته/OTHER و نتیجهٔ عمومی رزرو/خاتمه صریح شوند. دو پروندهٔ یک سفر بعد از تحویل یکی مستقل بمانند. H3، M3 |
| داشبورد و واگذاری (HTML #step-8/9/15) | GET support/cases، claim/transfer، PATCH و POST notes | قرارداد لیست صف/مالکان و فیلترها، فهرست عاملان فعال یا روش انتخاب مقصد، خواندن یادداشت مجاز و نمای محدود تماس با راننده. نقش Driver/منبع تماس در V3 و فاز ۰۸ جدول مستقل ندارد؛ دسترسی و منبع باید تعیین شود. H2، M1 |
| چت زنده و خلاصه (HTML #step-5/6/10) | GET/POST messages، GET ai-stream، request-support | stop/retry و بازیابی turn، DTO رویداد و resume، تولید/خواندن/ویرایش/تأیید/رد خلاصه و رابط داخلی AIProvider با ورودی مجاز و خروجی typed. ModelRun در مدل پایه غایب است؛ شکل ذخیرهٔ تلاش و پیام ناقص بین طرح‌ها متفاوت است. H7، M2 |
| ثبت گزارش، جست‌وجو و تطبیق (HTML #step-11/12) | POST driver-reports و POST/GET found-items | خواندن با کد، جزئیات/اصلاح گزارش، کاندید و تأیید/رد تطبیق. CaseItemMatch با FK مرکب فقط در V3 دیده شد؛ ذخیرهٔ تاریخچهٔ تصمیم هویت چند نامزد در V3 هم صریح نیست. تعیین تکلیف نیاز به موجودیت مستقل Match یا روش جایگزین. C1، H4 |
| ادغام (HTML #step-13، README سناریوی ۴) | merge برای وصل کردن report_ids به item_id | تعارض دو ریشه، تصمیم SAME/DISTINCT و حفظ شناسهٔ تاریخی در قرارداد API نیست. رابط حل کد/alias باید همان وضعیت ریشه را برای هر دو کد برگرداند. C1، H4 |
| رزرو، لغو، بستن (HTML #step-14/16/18) | POST reserve/cancel، PATCH case و GET events | نسخهٔ دیده‌شده، دلیل رزرو، نمای تاریخچه و فرمان بستن بدون تحویل با دلیل و لغو اختیاری هماهنگ؛ PATCH فعلی فیلد دلیل ندارد. Expiry تنها در صورت تصویب نیاز به تاریخ پایان و سرویس گذار دارد. H4–H5 |
| تحویل و سابقه (HTML #step-17/19، README §۴.۵) | POST deliver، GET events و replay عمومی | رسید حداقلی و سیاست دسترسی بعد از خاتمه؛ موجودیت Delivery در V3، معادل فیلدی در فاز ۰۸ و طرح پایه. انتخاب مدرک مستقل یا فیلد، و کلید ارتباط پیام/رویداد با تحویل تعیین شود. C3 |
| همگام‌سازی و مرز ماژول‌ها (README §§۳–۵، ADR-010) | قراردادهای سطح سرویس پیشنهاد شده‌اند | رابط‌های `CurrentUser`، مجوز مالک جاری و خواندن سفر، فرمان بین‌ماژولی تحویل با یک Unit of Work، ذخیرهٔ رویداد/رسید و اعلان پس از commit باید امضای مشترک داشته باشند. Outbox فقط در صورت تضمین اعلان. نسخهٔ snapshot و ترتیب پاسخ‌ها صریح شوند. C2–C3، H8 |
| رخداد و تاریخچه | GET case events و payload داخلی در مدل‌ها | CaseAssignment در طرح ۱۶جدولی غایب است؛ ItemEvent مستقل در فاز ۰۸ و ReservationEvent در V3 وجود دارد. امکان یک taxonomy مشترک یا چند جدول با correlation نیازمند تصمیم است. CaseEventPublic باید type/payload و فیلدهای مجاز هر نوع را تعیین کند. H5 |

## ۹. وضعیت‌ها و انتقال‌های ناسازگار

| محور | وضعیت‌های مستند و اختلاف | شرط لازم برای هم‌راستایی |
|---|---|---|
| پرونده | پایه OPEN → WAITING_FOR_AGENT → IN_PROGRESS → RESOLVED، CLOSED پایانی؛ V3 و فاز ۰۸ AI_ACTIVE → WAITING_FOR_OPERATOR → IN_PROGRESS → CLOSED؛ ERD ۱۶جدولی state/outcome متنی بدون enum صریح؛ API نوع CaseStatus را ارجاع می‌دهد | مشخص شود OPEN معادل AI_ACTIVE است یا حالت دیگری؛ RESOLVED، reopen و خاتمهٔ با/بدون تحویل تصمیم‌گیری شوند. mapping و اجازهٔ گذار PATCH را آزمون کنید. H3، H5 |
| مالکیت در پایان | V3 با CLOSED مسئول را خالی و دوره را تمام می‌کند؛ فاز ۰۸ امکان آخرین مسئول در فیلد جاری را توصیف می‌کند. release بدون انتقال و override ناظر قطعی نیست | تا روشن شدن استثناها، تعریف «دورهٔ باز» از «عامل تاریخی» در تصمیم و DTO مستقل باشد. C2، H2 |
| وسیله | پایه AVAILABLE/RESERVED/DELIVERED/WITHDRAWN ذخیره‌شده؛ V3 دارای MERGED و فاقد WITHDRAWN؛ فاز ۰۸ AVAILABLE/RESERVED/DELIVERED از رزرو ریشه محاسبه می‌شود؛ ERD ۱۶جدولی وضعیت مستقل وسیله نشان نمی‌دهد | یک منبع حقیقت، نحوهٔ بازگشت بعد از لغو و رفتار alias/withdrawn در پاسخ API. C1، H4 |
| رزرو | پایه ACTIVE/CANCELLED/DELIVERED/EXPIRED؛ V3 ACTIVE/CANCELLED/COMPLETED؛ فاز ۰۸ ACTIVE/CANCELLED/DELIVERED؛ شکل بازه‌ای README §۲.۵، AVAILABLE/RESERVED را در نمودار با عنوان Reservation Lifecycle به‌کار می‌برد | چرخهٔ وسیله و رزرو را جدا کنید؛ COMPLETED ↔ DELIVERED را فقط طبق نگاشت تصویب‌شده ترجمه کنید؛ تا تصمیم انقضا، مسیر release-on-expiry الزام قطعی نیست. H4–H5 |
| نتیجهٔ خاتمه | V3 برای DELIVERED کد ITEM_DELIVERED می‌خواهد و برای WITHOUT_DELIVERY کد/دلیل؛ فاز ۰۸ closure_reason_code را حذف کرده و دلیل برای DELIVERED تهی است. پایه closure taxonomy کامل ندارد | نتیجهٔ عمومی، دلیل خصوصی، عامل، timestamp و شرایط نهایی مشترک شوند. C3–C4، H5 |
| پیام و اجرا | API Message: PENDING/COMPLETED/FAILED؛ DB پایه CANCELLED هم دارد؛ V3 و فاز ۰۸ STREAMING نیز دارند. run در V3 پنج وضعیت از PENDING تا CANCELLED؛ فاز ۰۸ QUEUED/RUNNING/COMPLETED/STOPPED/FAILED. نقش کارشناس SUPPORT_AGENT در پایه، OPERATOR در دو طرح و sender نوع AGENT در API است | ماشین‌های پیام، اجرا، SSE و نقش انسانی را جداگانه نگاشت کنید؛ شکست، توقف دستی، قطع اتصال و تصاحب پرونده اثر یکسان ندارند. H7، M1 |
| خلاصه و رویداد | V3 وضعیت STALE ذخیره‌شده و is_current، فاز ۰۸ STALE مشتق از hash. V3 رخداد COMPLETED رزرو دارد و طرح پایه DELIVERY_COMPLETED پرونده؛ فاز ۰۸ رخداد وسیله برای تغییر/ادغام و case_events عمومی‌تر دارد | دربارهٔ تازگی و منشأ رویداد تصمیم بگیرید؛ drift متن، trigger و نمای عمومی بر اساس جدول گذار آزمون شوند. H5، M2 |

## ۱۰. پوشش سناریوهای تکلیف و تخصیص

تمام سناریوهای شماره‌گذاری‌شدهٔ README §۶ و اقلام مرتبط در §۹، جریان V3 و معیارهای issueهای وابسته در این جدول ردیابی شده‌اند. شمارهٔ سناریوی PDF اصلی قابل راستی‌آزمایی نبود.

| سناریو | مستند و پوشش | آزمون یا تصمیم لازم |
|---|---|---|
| ۱. ثبت مفقودی، سفر و پاسخ AI | README سناریوی ۱، HTML #step-3 تا ۶، POST cases و GET ai-stream؛ پوشش جزئی | حفظ پیام اول در شکست و retry، دسترسی مالک، دو پرونده در یک سفر. H3، H7 |
| ۲. claim هم‌زمان دو کارشناس | README سناریوی ۲، HTML #step-8، POST claim و strategy Concurrency tests؛ پوشش طراحی | یک برنده، ۴۰۹ بازنده، یک دوره و رویداد، فقط claim موفق همهٔ turnهای ناسازگار را متوقف کند. C2، H1، H7 |
| ۳. دو مسافر، یک وسیله | README سناریوی ۳، HTML #step-14 و POST reserve؛ پوشش طراحی با شکاف هویت | یک رزرو برنده و یک پیام؛ پروندهٔ بازنده باز و دادهٔ مسافر دیگر مخفی. C1، H4 |
| ۴. دو گزارش یک وسیله و یک گزارش مستقل | README سناریوی ۴؛ HTML اصلاح ۰۶ و #step-13، F-71/F-82 و F-93؛ merge فقط link-only | جست‌وجو با هر کد، منع ادغام دو رزرو فعال، تمایز F-93، حفظ provenance و سابقه. C1، H4 |
| ۵. انتقال و اقدام از صفحهٔ قدیمی | README سناریوی ۵؛ HTML #step-15 و POST transfer؛ پوشش جزئی | A به B، مقصد فعال و متفاوت، رزرو قبلی حفظ و B تحویل دهد، A نتواند ارسال/لغو/تحویل کند؛ دسترسی خواندن و یادداشت A طی H2 تعیین شود. C2، H8 |
| ۶. خطای سرور یا از دست رفتن پاسخ تحویل | README سناریوی ۶، HTML #step-17/19، POST deliver؛ پوشش طراحی با تعارض replay | rollback در هر گام، یک رسید پس از commit و restart حتی پس از پایان دوره، بدون تأیید تکراری. C3 |
| باز کردن پرونده، صف و توقف AI | README §۴.۳ و V3 #step-6/7/8 | باز کردن و درخواست پشتیبانی turn جاری را به‌تنهایی متوقف نکنند؛ سیاست آغاز turn تازه در صف مشخص شود. claim موفق و قطعهٔ آخر را هم‌زمان کنید. H7 |
| خاتمهٔ تخصیص، واگذاری دوباره و هدف نامعتبر | API، Endpoint proposal؛ V3 #step-15/17/18؛ ADR-004 | مقصد غیرفعال/همان عامل/نقش غیرعامل، retry transfer و تداخل دو انتقال، release/reassign مستقل و override فقط پس از تصمیم محصول. C2، H2 |
| لغو قدیمی، بستن و رقابت با عملیات دیگر | README §۹؛ HTML #step-16/18؛ API cancel و PATCH | بازپخش R1 بعد از R2، لغو با کلید تازه برای R1، بستن بدون رزرو و رقابت close/reserve و cancel/deliver، بدون تغییر تاریخچه. H4–H5 |
| خروج/ورود مجدد، پیام تکراری و چهار چت | README §۹، V3 #step-1/2/5/19، API client_message_id و refresh | یک حساب دیگر هیچ draft/رسیدی نبیند؛ تکرار واقعی deduplicate شود و متن برابر با کلید تازه مستقل بماند؛ چهار چت با fake بدون cross-talk. H6–H7، M3 |
| بازبینی خلاصه و اعلان دو نما | V3 #step-10/15/19؛ README §۸؛ قرارداد مستقیم ناقص | پاسخ خلاصه دیررس و پاسخ HTTP قدیمی بر ویرایش یا مالک جدید غلبه نکنند؛ سنجش زمان اعلان و نمای مبتنی بر نسخه. M2، H8 |

## ۱۱. پوشش آزمونِ مفقود

[strategy](../architecture/testing-strategy.md) مسابقهٔ رزرو و claim، transfer در رقابت با mutation، merge، rollback تحویل، قطع AI/SSE و restart را پیش‌بینی می‌کند. جدول زیر مواردی را مشخص می‌کند که یا در آن سند به‌صورت صریح و کامل ردیابی نشده‌اند یا برایشان suite اجرایی موجود نیست. هیچ مدرکی برای اجرای آزمون پروژه در snapshot پیدا نشد.

| اولویت و لایه | آزمون تکمیلی و معیار قبولی |
|---|---|
| P0 ـ PostgreSQL واقعی | اتصال‌های مستقل با barrier برای claim و رزرو، دو alias یک جسم، مسابقهٔ merge/رزرو و close/رزرو. شاخص جزئی و رفتار درج مستقیم، عدم حذف رزرو پایانی، تطابق مالک و رخدادها و rollback کامل را کنار جواب API بررسی کنید. C1–C3، H1، H5 |
| P0 ـ API و دفتر درخواست | لغو قدیمی R1 پس از R2؛ retry با کلید یکسان و متفاوت. تحویل بعد از commit با restart و سلب مالکیت، replay محدود و مجاز، حساب متفاوت و بدنه/هدف تغییرکرده. C3، H4، H6 |
| P0 ـ حریم خصوصی و AI آفلاین | دو مسافر و دو کارشناس، رشتهٔ sentinel در یادداشت و مشخصات راننده، خطا/stream/receipt/summary پاک؛ claim مقابل آخرین قطعه، دو اتصال، reconnect، چهار جلسه و restart با حفظ متن اصلی. C4، H7 |
| P1 ـ قرارداد و migration | snapshot نوع‌ها/enum/UUID و وضعیت خطا، ورودی نامعتبر از مرورگر، drift بین ERD و schema، نصب تمیز و ارتقا همراه دادهٔ قبلی دارای ردیف تاریخی. constraint/trigger با DB واقعی و دادهٔ مصنوعی سنجیده شود. H1، H3، M1، M4 |
| P1 ـ مرورگر و استقرار | صف، انتقال با حفظ draft و رزرو، دو UI با پاسخ قدیمی، خروج و جداسازی حساب، دلایل خصوصی و نمای عمومی، باز‌اتصال به SSE از پشت reverse proxy با کنترل buffering/timeout و اندازه‌گیری زمان به‌روزرسانی. H2، H8، M3 |
| P1 ـ اجرای خلاصه و رویداد | پاسخ وارونه دو خلاصه و ویرایش انسانی، حد توکن توافقی، پیام تازه، مجوز و نبود API key؛ وضعیت بدون رویداد و رخداد ناهماهنگ را در سطح سرویس و PostgreSQL منتخب رد کنید. H5، M2 |

## ۱۲. تصمیم‌های باز کسب‌وکار

موارد زیر برای تصمیم تیم هستند. شواهد تفاوت فایل‌ها در یافته‌ها آمده و به نتیجهٔ نهایی ایشوهای دیگر نسبت داده نشده است.

| تصمیم | اثر و مسئول پیشنهادی بر اساس ADR-010 |
|---|---|
| الزام سفر، پرونده به ازای شیء، چند پروندهٔ هم‌زمان روی سفر و reopen | تغییر nullability، DTO، کاردینالیتی تحویل و آزمون استقلال پرونده‌ها؛ مدیر پروژه با A/B/C |
| هویت مرجع وسیله، منشأ گزارش راننده و کلید نرمال‌شده، معیار مشکوک‌بودن و نگهداری تاریخچهٔ تصمیم زوج‌ها | تعیین زمان ایجاد ریشه، دسترسی اطلاعات تماس و ادغام؛ C و مدیر پروژه |
| یک رزرو فعال به ازای پرونده، انقضا/TTL، عامل مجاز لغو یا بستن، بازگشت به موجودی، WITHDRAWN و رزرو دوباره | تغییر حالت، قیود، worker و قرارداد لغو/بستن؛ C و B با مدیر پروژه |
| معنی تحویل فیزیکی، مدرک، زمان مورد قبول و مخاطب، راه بازیابی رسید پس از پایان مالکیت، مدت نگهداشت | انتخاب Delivery مستقل یا فیلدی، سیاست replay و حداقل افشا؛ C، B، امنیت و مدیر پروژه |
| نقش‌ها و مالکیت؛ مالک چند پرونده، مشاهدهٔ عامل قبلی، یادداشت مشترک، supervisor، release/reassign یا لغو توسط مسافر | جدول سیاست و ماشین وضعیت؛ B، امنیت و مدیر پروژه |
| ورود email/username، refresh، ابطال، بازیابی حساب، نرخ درخواست، منبع ورود سفر و دادهٔ مرجع | تعیین schema هویت و نشست و سیاست مرورگر؛ A و امنیت |
| سیاست turn در صف، انصراف مشتری، چند تب/پردازش، حفظ پاسخ ناقص، نوع مدل و نحوهٔ خلاصه و نگهداشت/حذف | قرارداد SSE، سیاست دادهٔ مجاز و بازیابی؛ B و امنیت |
| دامنهٔ اعلان دو ثانیه‌ای، تضمین تحویل، نوع انتقال و retention رویدادها، حجم/صفحه‌بندی و اهداف عملیاتی | تصمیم SSE/polling و Outbox مشروط، قرارداد نسخه و CI؛ هر سه تیم و مدیر پروژه |

## ۱۳. برنامهٔ پیشنهادی اصلاح

| ترتیب | اقدام و معیار عبور | هماهنگی |
|---|---|---|
| ۱ | تصمیم‌های P0 دربارهٔ هویت وسیله، کاردینالیتی، مالک جاری، رسید و دادهٔ خصوصی را ثبت کنید. معیار عبور، سیاست مشترک قابل آزمون برای تمام هشت ناوردا | مدیر پروژه، A/B/C و #11–#13؛ C1–C4 |
| ۲ | ERD و فرهنگ دادهٔ منتخب، نگاشت نام/نوع/enum، state table، مجوز سطح شیء و فهرست قید و قفل را با تصمیم تیم منتشر کنید. انتخاب طرح و تملک migration نیاز به تایید انسانی دارد | #11 با B/C؛ H1، H3–H5، M1 |
| ۳ | OpenAPI/DTO و قرارداد SSE/رسید را با جریان‌ها، خطا، کلید، نسخه، idempotency و مجوز تطبیق دهید. امضاهای سرویس و تراکنش تحویل را مشترک کنید | #12 و #13 با A/B/C؛ H2–H8، M2–M3 |
| ۴ | سناریوهای §۱۰ و §۱۱ را در suite PostgreSQL، قرارداد، مرورگر و fake AI اجرا کنید و تفاوت سند/رفتار را پیش از ادغام حل کنید | همهٔ تیم‌ها؛ M4 |
| ۵ | پیوندهای ۴+۱ و نسخهٔ رسمی را پس از cross-review در مسیر تصویب #15 همگرا کنید | مدیر پروژه و بازبین انسانی؛ L1–L2 |

## ۱۴. وابستگی‌های بین تیمی

| ایشو و دامنهٔ تأییدشده در GitHub | ورودی قابل مشاهده و کمبود | استفاده و یافته‌های مشروط |
|---|---|---|
| [#11 — طراحی‌های داده، ERD و مدل دامنه](https://github.com/quera-team/Tracking-Lost-Staff/issues/11). ERD نهایی، جداول و ستون‌ها، PK/FK، قیود/ایندکس، چرخه، تراکنش و مقایسهٔ شش ناوردا | گزارش نهایی در snapshot موجود نیست. [PR باز #18](https://github.com/quera-team/Tracking-Lost-Staff/pull/18/changes) فایل پیشنهادی `docs/architecture/database-designs-erds-domain-model-11.md` در commit ‏`8acf562` دارد. §§۸، ۱۱–۱۳ آن schema پیشنهادی، تراکنش، آزمون و تصمیم‌های باز دربارهٔ هویت، کاردینالیتی و replay را نشان می‌دهد. ERD/قیود نهایی و تأیید تیم و رفتار مورد انتظار ارتقا همچنان ورودی لازم‌اند | شاهد اصلی C1–C3 و H1/H4/H5 فایل‌های مبناست؛ انتخاب مدل availability، کاردینالیتی و قالب رسید پیشنهادی و مشروط است |
| [#12 — قرارداد API](https://github.com/quera-team/Tracking-Lost-Staff/issues/12). روش و URL، schema، auth، خطا، idempotency و قالب SSE به همراه ماتریس پوشش عملیات | شرح و معیارها دیده شد. گزارش نهایی، OpenAPI/DTO نسخه‌دار، سیاست refresh، خطای استاندارد، فهرست عملیات غایب، SSE stop/retry/resume و قرارداد receipt لازم‌اند | H3–H8، M1–M3 نسبت به API پیشنهادی موجود سنجیده شده‌اند؛ شکل endpoint و نگاشت وضعیت در انتظار تأیید است |
| [#13 — امنیت و هم‌زمانی](https://github.com/quera-team/Tracking-Lost-Staff/issues/13). JWT، مالکیت مسافر/عامل، یادداشت و راننده، ایزولاسیون AI، race، replay، تحویل، restart و پاسخ دیررس مرورگر | شرح و معیارها دیده شد. گزارش نهایی، ماتریس دسترسی پس از انتقال/خاتمه، allow-list دقیق، پروتکل lock/recovery و شواهد PostgreSQL و آزمون امنیتی موجود نبود | ریسک‌های C2–C4 و H2/H6–H8 مستند هستند؛ جزئیات دفاع، مرز replay و سیاست چندپردازشی provisional هستند |

تفاوت‌های قابل مشاهده، مانند سفر اختیاری در API و اجباری در دو DBML، یا اختلاف رفتار مالک پس از پایان، مستقل از خروجی آن ایشوها هستند. سناریوی شکست هر یافته پیامد محتمل است و تصمیم‌های §۱۲ و پیشنهادهای §۱۳ تا دریافت ورودی و بازبینی تیم موقت‌اند. پوشش کامل تکلیف به PDF اصلی و نسخهٔ معتبر جریان طراحی وابسته است. گزارش، نتیجهٔ بررسی معماری روی snapshot و چند منبع خواندنی GitHub است و برای تصویب تیم و بازبینی انسانی ارائه می‌شود.
