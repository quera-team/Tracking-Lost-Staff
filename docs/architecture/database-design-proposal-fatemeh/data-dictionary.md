# فرهنگ داده‌ها (Data Dictionary)

مبنای این سند پاورپوینت نهایی، اسلایدهای ۴ تا ۲۰ است. PK = کلید اصلی، FK = کلید خارجی، UNIQUE = یکتا، NULL = اختیاری، CHECK = محدودیت مقدار، INDEX = ایندکس. نوع داده‌ها برای PostgreSQL پیشنهاد شده‌اند.


## users

کاربرد در فرآیند: در ورود، احراز هویت، مالکیت پرونده و کنترل دسترسی استفاده می‌شود.

| فیلد | نوع داده | قید / رابطه | معنی و کاربرد |
|---|---|---|---|
| `id` | UUID | Primary Key | شناسه داخلی کاربر |
| `username` | VARCHAR(80) | UNIQUE, NOT NULL | نام کاربری ورود |
| `full_name` | VARCHAR(150) | NOT NULL | نام نمایشی |
| `password_hash` | TEXT | NOT NULL | هش رمز؛ رمز خام ذخیره نمی‌شود |
| `role` | VARCHAR(20) | CHECK, NOT NULL | PASSENGER یا OPERATOR |
| `is_active` | BOOLEAN | DEFAULT TRUE | فعال بودن حساب |
| `created_at` | TIMESTAMPTZ | NOT NULL | زمان ایجاد |
| `updated_at` | TIMESTAMPTZ | NOT NULL | آخرین تغییر |


## vehicles

کاربرد در فرآیند: برای اتصال سفر مسافر به خودرو و مقایسه با گزارش وسیله پیداشده استفاده می‌شود.

| فیلد | نوع داده | قید / رابطه | معنی و کاربرد |
|---|---|---|---|
| `id` | UUID | PK | شناسه داخلی خودرو |
| `vehicle_code` | VARCHAR(30) | UNIQUE, NOT NULL | کد اختصاصی خودرو در سیستم؛ مثل VH-001 |
| `plate_number` | VARCHAR(20) | NULL, INDEX | شماره پلاک خودرو، در صورت موجود بودن |
| `vehicle_type` | VARCHAR(50) | NOT NULL | نوع خودرو؛ مثل سواری، ون |
| `brand` | VARCHAR(80) | NULL | شرکت سازنده؛ مثل Toyota، Peugeot |
| `model` | VARCHAR(80) | NULL | مدل خودرو؛ مثل Corolla، 207 |
| `color` | VARCHAR(50) | NULL | رنگ خودرو؛ مثل سفید، مشکی |
| `created_at` | TIMESTAMPTZ | NOT NULL | زمان ثبت خودرو |


## trips

کاربرد در فرآیند: هنگام ایجاد پرونده، مسافر یکی از سفرهای خودش را انتخاب می‌کند.

| فیلد | نوع داده | قید / رابطه | معنی و کاربرد |
|---|---|---|---|
| `id` | UUID | PK | شناسه سفر |
| `passenger_id` | UUID | FK → users | مالک سفر |
| `vehicle_id` | UUID | FK → vehicles | خودروی سفر |
| `started_at` | TIMESTAMPTZ | NOT NULL | زمان شروع |
| `ended_at` | TIMESTAMPTZ | NULL | زمان پایان |
| `origin` | TEXT | NULL | مبدأ |
| `destination` | TEXT | NULL | مقصد |
| `created_at` | TIMESTAMPTZ | NOT NULL | زمان ثبت |


## item_categories

کاربرد در فرآیند: در ثبت پرونده مفقودی و گزارش وسیله پیداشده، نوع وسیله را استاندارد می‌کند.

| فیلد | نوع داده | قید / رابطه | معنی و کاربرد |
|---|---|---|---|
| `id` | UUID | PK | شناسه دسته |
| `code` | VARCHAR(50) | UNIQUE | کد پایدار مانند PHONE یا BAG |
| `title` | VARCHAR(100) | NOT NULL | عنوان قابل نمایش |
| `is_active` | BOOLEAN | DEFAULT TRUE | فعال بودن دسته |


## cases

کاربرد در فرآیند: هسته اصلی پیگیری؛ از ثبت اولیه تا درخواست کارشناس، رزرو، تحویل یا بستن بدون تحویل.

| فیلد | نوع داده | قید / رابطه | معنی و کاربرد |
|---|---|---|---|
| `id` | UUID | PK | شناسه داخلی پرونده |
| `tracking_code` | VARCHAR(30) | UNIQUE | کد پیگیری نمایشی مثلا: CASE-14 |
| `passenger_id` | UUID | FK → users | مالک پرونده |
| `trip_id` | UUID | FK مرکب با passenger_id | سفر انتخاب‌شده |
| `category_id` | UUID | FK → item_categories | نوع وسیله مفقودی |
| `title` | VARCHAR(180) | NOT NULL | عنوان کوتاه: کیس هندزفری |
| `description` | TEXT | NOT NULL | توضیح اولیه مسافر |
| `item_attributes` | JSONB | DEFAULT {} | رنگ، برند، مدل و ویژگی‌ها |
| `lost_location` | TEXT | NULL | محل احتمالی مفقودی |
| `lost_at` | TIMESTAMPTZ | NULL | زمان احتمالی مفقودی |


## cases — ادامه

کاربرد در فرآیند: هسته اصلی پیگیری؛ از ثبت اولیه تا درخواست کارشناس، رزرو، تحویل یا بستن بدون تحویل.

| فیلد | نوع داده | قید / رابطه | معنی و کاربرد |
|---|---|---|---|
| `status` | VARCHAR(30) | CHECK | AI_ACTIVE / WAITING_FOR_OPERATOR / IN_PROGRESS / CLOSED |
| `current_operator_id` | UUID | FK → users, NULL | کارشناس مسئول جاری |
| `closure_type` | VARCHAR(30) | NULL | DELIVERED یا WITHOUT_DELIVERY |
| `closure_reason_code` | VARCHAR(50) | NULL | ITEM_DELIVERED / PASSENGER_FOUND_ELSEWHERE / ITEM_NOT_FOUND / PASSENGER_CANCELLED / OTHER |
| `closure_reason` | TEXT | NULL | دلیل بستن بدون تحویل |
| `closed_at` | TIMESTAMPTZ | NULL | زمان بسته‌شدن |
| `created_at` | TIMESTAMPTZ | NOT NULL | زمان ایجاد |
| `updated_at` | TIMESTAMPTZ | NOT NULL | آخرین تغییر |


## messages

کاربرد در فرآیند: گفتگوی مسافر با AI و سپس کارشناس؛ همچنین پیام‌های سیستمی قابل نمایش در چت.

| فیلد | نوع داده | قید / رابطه | معنی و کاربرد |
|---|---|---|---|
| `id` | UUID | PK | شناسه پیام سمت سرور |
| `case_id` | UUID | FK → cases | پرونده مربوط |
| `idempotency_key` | UUID | UNIQUE در پرونده | تشخیص ارسال تکراری |
| `sender_type` | VARCHAR(20) | CHECK | PASSENGER / AI / OPERATOR / SYSTEM |
| `sender_user_id` | UUID | FK → users, NULL | فرستنده انسانی؛ برای AI تهی |
| `content` | TEXT | NOT NULL | متن پیام |
| `status` | VARCHAR(20) | CHECK | PENDING / STREAMING / COMPLETED / FAILED / CANCELLED |
| `created_at` | TIMESTAMPTZ | NOT NULL | زمان ایجاد |
| `completed_at` | TIMESTAMPTZ | NULL | زمان تکمیل |


## case_internal_notes

کاربرد در فرآیند: کارشناس برای همکاران نکته می‌نویسد؛ این متن برای مسافر قابل مشاهده نیست.

| فیلد | نوع داده | قید / رابطه | معنی و کاربرد |
|---|---|---|---|
| `id` | UUID | PK | شناسه یادداشت |
| `case_id` | UUID | FK → cases | پرونده مربوط |
| `operator_id` | UUID | FK → users | نویسنده |
| `content` | TEXT | NOT NULL | متن یادداشت داخلی |
| `created_at` | TIMESTAMPTZ | NOT NULL | زمان ثبت |
| `updated_at` | TIMESTAMPTZ | NOT NULL | زمان ویرایش |


## case_assignments

کاربرد در فرآیند: هر بار پذیرش یا واگذاری پرونده به کارشناس جدید، یک دوره مسئولیت ثبت می‌شود.

| فیلد | نوع داده | قید / رابطه | معنی و کاربرد |
|---|---|---|---|
| `id` | UUID | PK | شناسه دوره مسئولیت |
| `case_id` | UUID | FK → cases | پرونده |
| `operator_id` | UUID | FK → users | کارشناس مسئول در این دوره |
| `assigned_by` | UUID | FK → users, NULL | عامل واگذاری |
| `assigned_at` | TIMESTAMPTZ | NOT NULL | شروع مسئولیت |
| `ended_at` | TIMESTAMPTZ | NULL | پایان؛ NULL یعنی جاری |
| `end_reason` | VARCHAR(30) | NULL | TRANSFERRED یا CLOSED |


## found_items

کاربرد در فرآیند: نماینده خود شیء واقعی؛ تمام گزارش‌هایی که به همان شیء اشاره می‌کنند به این رکورد وصل می‌شوند.

| فیلد | نوع داده | قید / رابطه | معنی و کاربرد |
|---|---|---|---|
| `id` | UUID | PK | شناسه وسیله فیزیکی |
| `category_id` | UUID | FK → item_categories | دسته وسیله |
| `title` | VARCHAR(180) | NOT NULL | عنوان وسیله |
| `attributes` | JSONB | DEFAULT {} | ویژگی‌های قابل مقایسه |
| `status` | VARCHAR(20) | CHECK | AVAILABLE / RESERVED / DELIVERED |
| `created_by` | UUID | FK → users | کارشناس ایجادکننده |
| `created_at` | TIMESTAMPTZ | NOT NULL | زمان ایجاد |
| `updated_at` | TIMESTAMPTZ | NOT NULL | آخرین تغییر |


## found_item_reports

کاربرد در فرآیند: هر تماس/گزارش راننده یک کد مستقل دارد؛ گزارش‌ها بعداً می‌توانند به یک وسیله فیزیکی متصل شوند.

| فیلد | نوع داده | قید / رابطه | معنی و کاربرد |
|---|---|---|---|
| `id` | UUID | PK | شناسه گزارش |
| `tracking_code` | VARCHAR(30) | UNIQUE | کد پیگیری مانند F-71 |
| `found_item_id` | UUID | FK → found_items, NULL | وسیله فیزیکی شناسایی‌شده |
| `created_by_operator_id` | UUID | FK → users | کارشناس ثبت‌کننده |
| `vehicle_id` | UUID | FK → vehicles, NULL | خودرو |
| `category_id` | UUID | FK → item_categories | نوع وسیله |
| `description` | TEXT | NOT NULL | شرح گزارش |
| `found_location` | TEXT | NULL | محل پیدا شدن |
| `found_at` | TIMESTAMPTZ | NULL | زمان پیدا شدن |
| `private_clue` | TEXT | محرمانه | نشانه خصوصی؛ فقط پنل کارشناس |
| `created_at` | TIMESTAMPTZ | NOT NULL | زمان ثبت |
| `updated_at` | TIMESTAMPTZ | NOT NULL | آخرین اصلاح |


## case_item_matches

کاربرد در فرآیند: ثبت نتیجه مقایسه پرونده مفقودی با وسیله فیزیکی پیداشده.

| فیلد | نوع داده | قید / رابطه | معنی و کاربرد |
|---|---|---|---|
| `id` | UUID | PK | شناسه تطبیق |
| `case_id` | UUID | FK → cases | پرونده مفقودی |
| `found_item_id` | UUID | FK → found_items | وسیله احتمالی |
| `created_by_operator_id` | UUID | FK → users | کارشناس ایجادکننده |
| `status` | VARCHAR(20) | CHECK | CANDIDATE / CONFIRMED / REJECTED |
| `match_score` | NUMERIC(5,2) | NULL | امتیاز الگوریتمی اختیاری |
| `reason` | TEXT | NULL | دلیل نمایش/تطبیق |
| `created_at` | TIMESTAMPTZ | NOT NULL | زمان ایجاد |
| `updated_at` | TIMESTAMPTZ | NOT NULL | آخرین تغییر |


## reservations

کاربرد در فرآیند: کنارگذاشتن موقت یک وسیله فیزیکی برای یک پرونده مشخص.

| فیلد | نوع داده | قید / رابطه | معنی و کاربرد |
|---|---|---|---|
| `id` | UUID | PK | شناسه رزرو |
| `case_id` | UUID | FK → cases | پرونده مقصد |
| `found_item_id` | UUID | FK → found_items | وسیله فیزیکی، نه گزارش |
| `match_id` | UUID | NULL | تطبیق مرتبط |
| `reserved_by_operator_id` | UUID | FK → users | کارشناس مسئول هنگام رزرو |
| `status` | VARCHAR(20) | CHECK | ACTIVE / CANCELLED / COMPLETED |
| `reservation_reason` | TEXT | NULL | توضیح رزرو |
| `cancellation_reason` | TEXT | NULL | دلیل اجباری لغو |
| `idempotency_key` | UUID | UNIQUE | جلوگیری از ثبت دوباره |
| `reserved_at` | TIMESTAMPTZ | NOT NULL | زمان رزرو |
| `ended_at` | TIMESTAMPTZ | NULL | زمان پایان |


## deliveries

کاربرد در فرآیند: ثبت قطعی تحویل وسیله؛ باید همراه با بستن پرونده و تغییر وضعیت‌ها در یک تراکنش انجام شود.

| فیلد | نوع داده | قید / رابطه | معنی و کاربرد |
|---|---|---|---|
| `id` | UUID | PK | شناسه تحویل |
| `reservation_id` | UUID | UNIQUE, FK | رزرو مبنا |
| `case_id` | UUID | UNIQUE, FK | پرونده تحویل‌گیرنده |
| `found_item_id` | UUID | UNIQUE, FK | وسیله تحویل‌شده |
| `delivered_by_operator_id` | UUID | FK → users | کارشناس ثبت‌کننده |
| `delivered_at` | TIMESTAMPTZ | NOT NULL | زمان تحویل |
| `notes` | TEXT | NULL | توضیحات |
| `idempotency_key` | UUID | UNIQUE | جلوگیری از تحویل تکراری |


## reservation_events

کاربرد در فرآیند: نگهداری زمان، عامل و دلیل هر رخداد رزرو، لغو یا تکمیل.

| فیلد | نوع داده | قید / رابطه | معنی و کاربرد |
|---|---|---|---|
| `id` | UUID | PK | شناسه رویداد |
| `reservation_id` | UUID | FK → reservations | رزرو مربوط |
| `actor_operator_id` | UUID | FK → users | کارشناس انجام‌دهنده |
| `event_type` | VARCHAR(20) | CHECK | RESERVED / CANCELLED / COMPLETED |
| `reason` | TEXT | NULL | دلیل رخداد |
| `idempotency_key` | UUID | UNIQUE | جلوگیری از ثبت تکراری |
| `created_at` | TIMESTAMPTZ | NOT NULL | زمان رخداد |


## case_summaries

کاربرد در فرآیند: ذخیره خلاصه تولیدشده توسط AI و وضعیت بازبینی کارشناس.

| فیلد | نوع داده | قید / رابطه | معنی و کاربرد |
|---|---|---|---|
| `id` | UUID | PK | شناسه خلاصه |
| `case_id` | UUID | FK → cases | پرونده |
| `content` | TEXT | NOT NULL | متن خلاصه |
| `source_message_id` | UUID | FK → messages, NULL | پیام مبنای خلاصه |
| `status` | VARCHAR(20) | CHECK | DRAFT / APPROVED / REJECTED / STALE |
| `reviewed_by_operator_id` | UUID | FK → users, NULL | کارشناس بازبین |
| `reviewed_at` | TIMESTAMPTZ | NULL | زمان بازبینی |
| `created_at` | TIMESTAMPTZ | NOT NULL | زمان ایجاد |


## case_events

کاربرد در فرآیند: ثبت تغییر وضعیت، درخواست کارشناس، واگذاری، رزرو، تحویل و رخدادهای مهم پرونده.

| فیلد | نوع داده | قید / رابطه | معنی و کاربرد |
|---|---|---|---|
| `id` | UUID | PK | شناسه رویداد |
| `case_id` | UUID | FK → cases | پرونده |
| `actor_user_id` | UUID | FK → users, NULL | عامل انسانی در صورت وجود |
| `actor_type` | VARCHAR(20) | CHECK | PASSENGER / OPERATOR / SYSTEM |
| `event_type` | VARCHAR(50) | NOT NULL | نوع رویداد |
| `metadata` | JSONB | DEFAULT {} | جزئیات تکمیلی رویداد |
| `created_at` | TIMESTAMPTZ | NOT NULL | زمان رخداد |
