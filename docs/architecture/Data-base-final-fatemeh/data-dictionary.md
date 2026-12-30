# فرهنگ داده‌ها (Data Dictionary)

مرجع: ERD.dbml (Phase 08)، PostgreSQL. قیود درج‌شده در Note باید در migration یا سرویس پیاده‌سازی شوند. نبود not null به معنی امکان NULL است؛ مقادیر پیش‌فرض عین مرجع هستند.

## users

| فیلد | نوع داده | قید / پیش‌فرض | معنی و کاربرد |
|---|---|---|---|
| `id` | `uuid` | pk, not null, default: `gen_random_uuid()` | شناسه پایدار حساب |
| `username` | `varchar(80)` | not null, unique | نام کاربری یکتا |
| `full_name` | `varchar(150)` | not null | نام نمایشی |
| `password_hash` | `text` | not null | هش رمز؛ هرگز در API برنگردد |
| `role` | `varchar(20)` | not null | نقش حساب |
| `is_active` | `boolean` | not null, default: true | فعال بودن حساب |
| `created_at` | `timestamptz` | not null, default: `now()` | زمان ایجاد |
| `updated_at` | `timestamptz` | not null, default: `now()` | زمان آخرین تغییر |

**قواعد جدول:** role IN (PASSENGER, OPERATOR)؛ username و full_name غیرخالی؛ سیاست نرمال‌سازی نام کاربری با تیم. | UNIQUE(username)

**روابط:**
- `trips.passenger_id > users.id`
- `cases.passenger_id > users.id`
- `cases.current_operator_id > users.id`
- `messages.sender_user_id > users.id`
- `case_assignments.operator_id > users.id`
- `case_assignments.assigned_by > users.id`
- `case_internal_notes.operator_id > users.id`
- `case_events.actor_user_id > users.id`
- `chat_summaries.edited_by > users.id`
- `chat_summaries.reviewed_by > users.id`
- `driver_reports.operator_id > users.id`
- `item_events.actor_user_id > users.id`
- `reservations.reserved_by > users.id`
- `reservations.cancelled_by > users.id`
- `reservations.delivered_by > users.id`
- `operation_requests.actor_user_id > users.id`

## vehicles

| فیلد | نوع داده | قید / پیش‌فرض | معنی و کاربرد |
|---|---|---|---|
| `id` | `uuid` | pk, not null, default: `gen_random_uuid()` | شناسه خودرو |
| `vehicle_identifier` | `varchar(80)` | NULL | شناسه بیرونی یا پلاک در صورت وجود |
| `make_model` | `varchar(120)` | NULL | مدل خودرو |
| `color` | `varchar(50)` | NULL | رنگ خودرو |
| `created_at` | `timestamptz` | not null, default: `now()` | زمان ثبت |

**قواعد جدول:** خودرو با id تطبیق داده شود؛ مدل و رنگ کلید هویت نیستند. | INDEX(vehicle_identifier) در صورت نیاز

**روابط:**
- `trips.vehicle_id > vehicles.id`
- `found_items.vehicle_id > vehicles.id`

## trips

| فیلد | نوع داده | قید / پیش‌فرض | معنی و کاربرد |
|---|---|---|---|
| `id` | `uuid` | pk, not null, default: `gen_random_uuid()` | شناسه سفر |
| `passenger_id` | `uuid` | not null | مالک سفر |
| `vehicle_id` | `uuid` | not null | خودروی سفر |
| `started_at` | `timestamptz` | not null | زمان شروع |
| `ended_at` | `timestamptz` | NULL | زمان پایان؛ NULL سفر ناتمام |
| `origin` | `text` | NULL | مبدأ اختیاری |
| `destination` | `text` | NULL | مقصد اختیاری |
| `created_at` | `timestamptz` | not null, default: `now()` | زمان ثبت |

**قواعد جدول:** ended_at >= started_at در صورت وجود؛ نقش passenger_id در سرویس کنترل شود. | UQ(id, passenger_id)؛ INDEX(passenger_id, ended_at)؛ INDEX(vehicle_id, ended_at)

**ایندکس‌های تعریف‌شده:**
```text
(id, passenger_id) [unique]
    (passenger_id, ended_at)
    (vehicle_id, ended_at)
```

**روابط:**
- `trips.passenger_id > users.id`
- `trips.vehicle_id > vehicles.id`
- `cases.(trip_id, passenger_id) > trips.(id, passenger_id)`

## item_categories

| فیلد | نوع داده | قید / پیش‌فرض | معنی و کاربرد |
|---|---|---|---|
| `id` | `uuid` | pk, not null, default: `gen_random_uuid()` | شناسه دسته |
| `code` | `varchar(50)` | not null, unique | کد پایدار دسته |
| `title` | `varchar(100)` | not null | عنوان نمایش |
| `is_active` | `boolean` | not null, default: true | قابل انتخاب برای ثبت جدید |

**قواعد جدول:** دسته OTHER برای سایر؛ در فرم نام وسیله الزامی است. | UNIQUE(code)

**روابط:**
- `cases.category_id > item_categories.id`
- `found_items.category_id > item_categories.id`

## cases

| فیلد | نوع داده | قید / پیش‌فرض | معنی و کاربرد |
|---|---|---|---|
| `id` | `uuid` | pk, not null | شناسه ثابت درخواست ثبت؛ تولید UUID |
| `tracking_code` | `varchar(30)` | not null, unique | کد پیگیری تولید سرور |
| `passenger_id` | `uuid` | not null | مالک پرونده از JWT |
| `trip_id` | `uuid` | not null | سفر متعلق به همین مسافر |
| `category_id` | `uuid` | not null | نوع وسیله |
| `title` | `varchar(180)` | not null | عنوان دسته یا نام وسیله برای سایر |
| `item_attributes` | `jsonb` | not null, default: `'{}'::jsonb` | ویژگی ساختاریافته؛ ابتدا خالی |
| `lost_location` | `text` | NULL | محل گم شدن در صورت قطعیت |
| `lost_at` | `timestamptz` | NULL | زمان گم شدن در صورت قطعیت |
| `status` | `varchar(30)` | not null, default: 'AI_ACTIVE' | وضعیت کسب و کار |
| `current_operator_id` | `uuid` | NULL | مسئول جاری یا آخرین مسئول هنگام بستن |
| `closure_type` | `varchar(30)` | NULL | نوع بستن |
| `closure_reason` | `text` | NULL | دلیل داخلی بستن بدون تحویل |
| `closed_at` | `timestamptz` | NULL | زمان بستن پرونده |
| `created_at` | `timestamptz` | not null, default: `now()` | زمان ثبت |
| `updated_at` | `timestamptz` | not null, default: `now()` | زمان تغییر قابل مشاهده |
| `revision` | `bigint` | not null, default: 0 | نسخه کلی snapshot پنل |

**قواعد جدول:** status: AI_ACTIVE / WAITING_FOR_OPERATOR / IN_PROGRESS / CLOSED؛ قبل تخصیص مسئول NULL؛ در IN_PROGRESS اجباری؛ CLOSED دارای closed_at و closure_type؛ WITHOUT_DELIVERY دلیل غیرخالی، DELIVERED دلیل NULL. قبل بسته شدن سه فیلد بستن NULL. revision >= 0. | UQ(tracking_code)؛ FK(trip_id, passenger_id) → trips(id, passenger_id)؛ INDEX(passenger_id, created_at)؛ INDEX(status, current_operator_id, category_id)

**ایندکس‌های تعریف‌شده:**
```text
(passenger_id, created_at)
    (status, current_operator_id, category_id)
```

**روابط:**
- `cases.passenger_id > users.id`
- `cases.category_id > item_categories.id`
- `cases.current_operator_id > users.id`
- `messages.case_id > cases.id`
- `case_assignments.case_id > cases.id`
- `case_internal_notes.case_id > cases.id`
- `case_events.case_id > cases.id`
- `llm_runs.case_id > cases.id`
- `chat_summaries.case_id > cases.id`
- `reservations.case_id > cases.id`
- `cases.(trip_id, passenger_id) > trips.(id, passenger_id)`

## messages

| فیلد | نوع داده | قید / پیش‌فرض | معنی و کاربرد |
|---|---|---|---|
| `id` | `uuid` | pk, not null, default: `gen_random_uuid()` | شناسه پیام |
| `case_id` | `uuid` | not null | پرونده پیام |
| `idempotency_key` | `uuid` | not null | کلید ثابت ارسال یا تلاش |
| `sender_type` | `varchar(20)` | not null | نوع فرستنده |
| `sender_user_id` | `uuid` | NULL | کاربر انسانی؛ AI و SYSTEM خالی |
| `content` | `text` | not null | متن؛ AI ابتدا رشته خالی |
| `status` | `varchar(20)` | not null | چرخه ثبت و پاسخ |
| `created_at` | `timestamptz` | not null, default: `now()` | زمان ایجاد پیام |
| `completed_at` | `timestamptz` | NULL | زمان تکمیل موفق |
| `reply_to_message_id` | `uuid` | NULL | مرجع سؤال مسافر برای AI |
| `sequence_no` | `bigint` | not null | ترتیب مثبت پیام در پرونده |

**قواعد جدول:** sender_type: PASSENGER / AI / OPERATOR / SYSTEM؛ status: PENDING / STREAMING / COMPLETED / FAILED / CANCELLED. پیام انسانی یا سیستمی COMPLETED با متن غیرخالی؛ completed_at فقط در COMPLETED. AI باید به سؤال همان پرونده اشاره کند؛ سایر senderها reply_to=NULL. | UQ(case_id,idempotency_key)؛ UQ(case_id,sequence_no)؛ UQ(id,case_id)؛ FK(reply_to_message_id,case_id) → messages(id,case_id)؛ یک AI فعال در هر پرونده (شاخص جزئی)

**ایندکس‌های تعریف‌شده:**
```text
(case_id, idempotency_key) [unique]
    (case_id, sequence_no) [unique]
    (id, case_id) [unique]
```

**روابط:**
- `messages.case_id > cases.id`
- `messages.sender_user_id > users.id`
- `messages.(reply_to_message_id, case_id) > messages.(id, case_id)`
- `llm_runs.(trigger_message_id, case_id) > messages.(id, case_id)`
- `messages.(id, case_id) - llm_runs.(response_message_id, case_id)`

## case_assignments

| فیلد | نوع داده | قید / پیش‌فرض | معنی و کاربرد |
|---|---|---|---|
| `id` | `uuid` | pk, not null, default: `gen_random_uuid()` | شناسه تخصیص |
| `case_id` | `uuid` | not null | پرونده |
| `operator_id` | `uuid` | not null | مسئول این دوره |
| `assigned_by` | `uuid` | NULL | عامل قبول یا واگذاری |
| `assigned_at` | `timestamptz` | not null, default: `now()` | شروع مسئولیت |
| `ended_at` | `timestamptz` | NULL | پایان مسئولیت |
| `end_reason` | `varchar(30)` | NULL | دلیل پایان دوره |

**قواعد جدول:** ended_at و end_reason هر دو NULL یا هر دو مقدار؛ ended_at >= assigned_at؛ پایان با TRANSFERRED یا CLOSED. مسئول فعال با cases.current_operator_id یکی باشد. | UQ(case_id) WHERE ended_at IS NULL؛ INDEX(case_id, assigned_at)

**ایندکس‌های تعریف‌شده:**
```text
(case_id, assigned_at)
```

**روابط:**
- `case_assignments.case_id > cases.id`
- `case_assignments.operator_id > users.id`
- `case_assignments.assigned_by > users.id`

## case_internal_notes

| فیلد | نوع داده | قید / پیش‌فرض | معنی و کاربرد |
|---|---|---|---|
| `id` | `uuid` | pk, not null | شناسه ثابت یادداشت برای retry |
| `case_id` | `uuid` | not null | پرونده |
| `operator_id` | `uuid` | not null | نویسنده احرازشده |
| `content` | `text` | not null | متن داخلی غیرخالی |
| `created_at` | `timestamptz` | not null, default: `now()` | زمان ثبت |
| `updated_at` | `timestamptz` | not null, default: `now()` | زمان تغییر |

**قواعد جدول:** هر دو کارشناس مجاز می‌توانند یادداشت بنویسند؛ ویرایش یا حذف در MVP ارائه نشود مگر با تصمیم تیم. | INDEX(case_id, created_at)

**ایندکس‌های تعریف‌شده:**
```text
(case_id, created_at)
```

**روابط:**
- `case_internal_notes.case_id > cases.id`
- `case_internal_notes.operator_id > users.id`

## case_events

| فیلد | نوع داده | قید / پیش‌فرض | معنی و کاربرد |
|---|---|---|---|
| `id` | `uuid` | pk, not null, default: `gen_random_uuid()` | شناسه رویداد |
| `case_id` | `uuid` | not null | پرونده |
| `actor_user_id` | `uuid` | NULL | عامل انسانی یا NULL برای SYSTEM |
| `actor_type` | `varchar(20)` | not null | نوع عامل |
| `event_type` | `varchar(50)` | not null | نوع رویداد استاندارد |
| `metadata` | `jsonb` | not null, default: `'{}'::jsonb` | جزئیات محدود، دلیل و شناسه درخواست |
| `created_at` | `timestamptz` | not null, default: `now()` | زمان رخداد |

**قواعد جدول:** actor_type: PASSENGER / OPERATOR / SYSTEM؛ عامل انسانی غیرNULL؛ SYSTEM بدون کاربر. رویدادها فقط INSERT؛ نه UPDATE/DELETE در عملیات عادی. | INDEX(case_id, created_at)

**ایندکس‌های تعریف‌شده:**
```text
(case_id, created_at)
```

**روابط:**
- `case_events.case_id > cases.id`
- `case_events.actor_user_id > users.id`

## llm_runs

| فیلد | نوع داده | قید / پیش‌فرض | معنی و کاربرد |
|---|---|---|---|
| `id` | `uuid` | pk, not null, default: `gen_random_uuid()` | شناسه تلاش |
| `case_id` | `uuid` | not null | پرونده |
| `purpose` | `varchar(16)` | not null | هدف فراخوانی |
| `trigger_message_id` | `uuid` | NULL | سؤال محرک در CHAT |
| `response_message_id` | `uuid` | unique | پیام پاسخ در CHAT |
| `attempt_no` | `integer` | not null, default: 1 | شماره تلاش |
| `request_key` | `uuid` | not null, unique | شناسه پایدار درخواست مدل |
| `status` | `varchar(16)` | not null | چرخه تلاش مدل |
| `model_name` | `varchar(120)` | NULL | نام مدل |
| `provider` | `varchar(120)` | NULL | ارائه‌دهنده |
| `input_tokens` | `integer` | NULL | توکن ورودی |
| `output_tokens` | `integer` | NULL | توکن خروجی |
| `source_hash` | `char(64)` | NULL | اثر انگشت چت برای SUMMARY |
| `created_at` | `timestamptz` | not null, default: `now()` | زمان ثبت درخواست، برای ترتیب تولید |
| `started_at` | `timestamptz` | NULL | زمان شروع مدل |
| `first_chunk_at` | `timestamptz` | NULL | زمان اولین قطعه در استریم |
| `finished_at` | `timestamptz` | NULL | زمان پایان تلاش |
| `error_code` | `varchar(80)` | NULL | کد خطای غیرحساس |

**قواعد جدول:** purpose CHAT/SUMMARY؛ status QUEUED/RUNNING/COMPLETED/STOPPED/FAILED. attempt_no >= 1؛ توکن غیرمنفی؛ SUMMARY پیام محرک/پاسخ NULL و source_hash اجباری؛ CHAT محرک اجباری و source_hash NULL. SUMMARY input_tokens <= 180 در صورت مقدار. | UQ(request_key)؛ UQ(response_message_id)؛ UQ(id,case_id)؛ FK مرکب هر مرجع پیام با case_id؛ INDEX(case_id,purpose,created_at)

**ایندکس‌های تعریف‌شده:**
```text
(id, case_id) [unique]
    (case_id, purpose, created_at)
```

**روابط:**
- `llm_runs.case_id > cases.id`
- `llm_runs.(trigger_message_id, case_id) > messages.(id, case_id)`
- `messages.(id, case_id) - llm_runs.(response_message_id, case_id)`
- `llm_runs.(id, case_id) - chat_summaries.(run_id, case_id)`

## chat_summaries

| فیلد | نوع داده | قید / پیش‌فرض | معنی و کاربرد |
|---|---|---|---|
| `id` | `uuid` | pk, not null, default: `gen_random_uuid()` | شناسه خلاصه |
| `case_id` | `uuid` | not null | پرونده |
| `run_id` | `uuid` | not null, unique | تلاش تولید متن |
| `source_hash` | `char(64)` | not null | اثر انگشت پیام‌های منبع |
| `content` | `text` | not null | متن سه بخشی؛ نسخه فعلی |
| `review_status` | `varchar(16)` | not null, default: 'DRAFT' | وضعیت بازبینی |
| `edited_by` | `uuid` | NULL | کارشناس ویرایش‌کننده |
| `reviewed_by` | `uuid` | NULL | عامل تأیید یا رد |
| `edit_version` | `integer` | not null, default: 1 | نسخه ویرایش برای تعارض |
| `created_at` | `timestamptz` | not null, default: `now()` | زمان تولید |
| `updated_at` | `timestamptz` | not null, default: `now()` | زمان آخرین تغییر |

**قواعد جدول:** DRAFT/APPROVED/REJECTED؛ DRAFT reviewed_by=NULL؛ در تأیید/رد اجباری. edit_version >= 1؛ run باید SUMMARY و COMPLETED باشد؛ source_hash برابر run. تازگی از hash چت محاسبه می‌شود؛ STALE ستون یا وضعیت ذخیره‌شده نیست. | UQ(run_id)؛ FK(run_id,case_id) → llm_runs(id,case_id)؛ INDEX(case_id,created_at)

**ایندکس‌های تعریف‌شده:**
```text
(case_id, created_at)
```

**روابط:**
- `chat_summaries.case_id > cases.id`
- `chat_summaries.edited_by > users.id`
- `chat_summaries.reviewed_by > users.id`
- `llm_runs.(id, case_id) - chat_summaries.(run_id, case_id)`

## found_items

| فیلد | نوع داده | قید / پیش‌فرض | معنی و کاربرد |
|---|---|---|---|
| `id` | `uuid` | pk, not null, default: `gen_random_uuid()` | شناسه وسیله |
| `vehicle_id` | `uuid` | not null | خودروی محل یافتن |
| `category_id` | `uuid` | not null | دسته وسیله |
| `title` | `varchar(180)` | not null | عنوان نمایشی |
| `merged_into_id` | `uuid` | NULL | ریشه یا مسیر ادغام؛ NULL یعنی اصلی |
| `version` | `bigint` | not null, default: 1 | نسخه برای صفحات قدیمی |
| `created_at` | `timestamptz` | not null, default: `now()` | زمان ایجاد |
| `updated_at` | `timestamptz` | not null, default: `now()` | زمان تغییر |

**قواعد جدول:** merged_into_id != id؛ جلوگیری از چرخه و ادغام نامعتبر در سرویس تحت قفل؛ version >= 1. وضعیت AVAILABLE/RESERVED/DELIVERED از reservations ریشه محاسبه شود. | INDEX(vehicle_id,category_id)؛ INDEX(merged_into_id)

**ایندکس‌های تعریف‌شده:**
```text
(vehicle_id, category_id)
    merged_into_id
```

**روابط:**
- `found_items.vehicle_id > vehicles.id`
- `found_items.category_id > item_categories.id`
- `found_items.merged_into_id > found_items.id`
- `driver_reports.item_id > found_items.id`
- `item_events.item_id > found_items.id`
- `item_events.related_item_id > found_items.id`
- `reservations.item_id > found_items.id`

## driver_reports

| فیلد | نوع داده | قید / پیش‌فرض | معنی و کاربرد |
|---|---|---|---|
| `id` | `uuid` | pk, not null, default: `gen_random_uuid()` | شناسه گزارش |
| `tracking_code` | `varchar(30)` | not null, unique | کد گزارش راننده |
| `item_id` | `uuid` | not null | وسیله اولیه گزارش |
| `operator_id` | `uuid` | not null | ثبت‌کننده |
| `found_at` | `timestamptz` | not null | زمان واقعی پیدا شدن |
| `found_location` | `varchar(200)` | not null | محل یافتن |
| `description` | `text` | NULL | توصیف ظاهری عمومی اختیاری |
| `private_marker` | `text` | not null | نشانه خصوصی؛ فقط پنل پشتیبانی |
| `created_at` | `timestamptz` | not null, default: `now()` | زمان ثبت |
| `updated_at` | `timestamptz` | not null, default: `now()` | زمان اصلاح |

**قواعد جدول:** found_location و private_marker غیرخالی؛ کدها و گزارش‌ها حذف نشوند. نشانه خصوصی هرگز در DTO مسافر یا prompt قرار نگیرد. | UQ(tracking_code)؛ INDEX(item_id,found_at)

**ایندکس‌های تعریف‌شده:**
```text
(item_id, found_at)
```

**روابط:**
- `driver_reports.item_id > found_items.id`
- `driver_reports.operator_id > users.id`
- `item_events.report_id > driver_reports.id`

## item_events

| فیلد | نوع داده | قید / پیش‌فرض | معنی و کاربرد |
|---|---|---|---|
| `id` | `uuid` | pk, not null, default: `gen_random_uuid()` | شناسه رویداد |
| `item_id` | `uuid` | not null | وسیله اصلی رویداد |
| `related_item_id` | `uuid` | NULL | طرف دیگر ادغام |
| `report_id` | `uuid` | NULL | گزارش مرتبط |
| `actor_user_id` | `uuid` | not null | کارشناس انجام‌دهنده |
| `event_type` | `varchar(40)` | not null | نوع رویداد |
| `metadata` | `jsonb` | not null, default: `'{}'::jsonb` | دلیل، request_id، تغییرات مجاز |
| `created_at` | `timestamptz` | not null, default: `now()` | زمان ثبت |

**قواعد جدول:** ITEM_CREATED / REPORT_EDITED / ITEMS_MERGED؛ در ادغام related_item_id اجباری و report_id NULL؛ در ثبت/اصلاح report_id اجباری. append-only. | INDEX(item_id,created_at)؛ INDEX(related_item_id)

**ایندکس‌های تعریف‌شده:**
```text
(item_id, created_at)
    related_item_id
```

**روابط:**
- `item_events.item_id > found_items.id`
- `item_events.related_item_id > found_items.id`
- `item_events.report_id > driver_reports.id`
- `item_events.actor_user_id > users.id`

## reservations

| فیلد | نوع داده | قید / پیش‌فرض | معنی و کاربرد |
|---|---|---|---|
| `id` | `uuid` | pk, not null, default: `gen_random_uuid()` | شناسه رزرو |
| `case_id` | `uuid` | not null | پرونده مقصد |
| `item_id` | `uuid` | not null | ریشه canonical هنگام رزرو |
| `status` | `varchar(16)` | not null, default: 'ACTIVE' | وضعیت رزرو |
| `reserved_by` | `uuid` | not null | کارشناس زمان رزرو |
| `reserve_reason` | `text` | not null | دلیل داخلی رزرو |
| `reserved_at` | `timestamptz` | not null, default: `now()` | زمان رزرو |
| `cancelled_by` | `uuid` | NULL | عامل لغو |
| `cancelled_at` | `timestamptz` | NULL | زمان لغو |
| `cancel_reason` | `text` | NULL | دلیل لغو |
| `delivered_by` | `uuid` | NULL | عامل تحویل |
| `delivered_at` | `timestamptz` | NULL | زمان تحویل |

**قواعد جدول:** ACTIVE/CANCELLED/DELIVERED؛ فعال همه فیلدهای لغو و تحویل NULL؛ لغوشده سه فیلد لغو اجباری، تحویل NULL؛ تحویل‌شده دو فیلد تحویل اجباری، لغو NULL. دلیل رزرو/لغو غیرخالی؛ زمان پایان >= reserved_at. | UQ(item_id) WHERE status IN (ACTIVE,DELIVERED)؛ UQ(case_id) WHERE status=ACTIVE (پیشنهاد MVP)؛ INDEX(case_id,reserved_at)

**ایندکس‌های تعریف‌شده:**
```text
(case_id, reserved_at)
```

**روابط:**
- `reservations.case_id > cases.id`
- `reservations.item_id > found_items.id`
- `reservations.reserved_by > users.id`
- `reservations.cancelled_by > users.id`
- `reservations.delivered_by > users.id`

## operation_requests

| فیلد | نوع داده | قید / پیش‌فرض | معنی و کاربرد |
|---|---|---|---|
| `id` | `uuid` | pk, not null, default: `gen_random_uuid()` | شناسه دفتر عملیات |
| `actor_user_id` | `uuid` | not null | درخواست‌کننده احرازشده |
| `operation` | `varchar(40)` | not null | نوع اقدام |
| `request_key` | `uuid` | not null | کلید ثابت اقدام |
| `payload_hash` | `char(64)` | not null | هش داده و هدف نرمال |
| `target_type` | `varchar(32)` | not null | نوع موجودیت نتیجه |
| `target_id` | `uuid` | not null | شناسه نتیجه موفق؛ مرجع عمومی |
| `result_code` | `smallint` | not null | کد HTTP نتیجه موفق |
| `result_payload` | `jsonb` | not null, default: `'{}'::jsonb` | پاسخ حداقلی غیرحساس |
| `created_at` | `timestamptz` | not null, default: `now()` | زمان ثبت |

**قواعد جدول:** result_code 200 تا 299؛ فقط نتیجه موفق در همان تراکنش ثبت شود. target_id چندریختی است و FK مستقیم ندارد؛ نوع و هویت در سرویس کنترل شود. تکرار کلید با hash متفاوت 409. | UQ(actor_user_id,operation,request_key)

**ایندکس‌های تعریف‌شده:**
```text
(actor_user_id, operation, request_key) [unique]
```

**روابط:**
- `operation_requests.actor_user_id > users.id`

