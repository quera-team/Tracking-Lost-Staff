# قوانین کسب‌وکار

مبنا: Phase 08 / ERD.dbml. سناریوهای زیر تفسیر اجرایی مدل هستند، نه تأیید اجرای آن.

## وضعیت‌ها

| موجودیت | وضعیت‌ها |
|---|---|
| cases | AI_ACTIVE / WAITING_FOR_OPERATOR / IN_PROGRESS / CLOSED |
| messages | PENDING / STREAMING / COMPLETED / FAILED / CANCELLED |
| llm_runs | QUEUED / RUNNING / COMPLETED / STOPPED / FAILED |
| chat_summaries | DRAFT / APPROVED / REJECTED |
| reservations | ACTIVE / CANCELLED / DELIVERED |
| found_items | AVAILABLE / RESERVED / DELIVERED (محاسباتی از رزرو ریشه) |

## سناریوهای اصلی

| اقدام | تغییر داده پیشنهادی |
|---|---|
| ثبت مفقودی | cases، messages حسب نیاز، case_events |
| گفتگو | messages و llm_runs؛ ترتیب پیام و کنترل تلاش مجدد |
| درخواست کارشناس | cases و case_events |
| پذیرش / واگذاری | cases، case_assignments و case_events؛ پایان مسئولیت قبلی در واگذاری |
| بررسی | chat_summaries، case_internal_notes و messages حسب نیاز |
| ثبت گزارش راننده | found_items، driver_reports و item_events |
| اصلاح گزارش / ادغام | driver_reports یا found_items و item_events؛ حفظ گزارش‌های قبلی |
| رزرو / لغو | reservations و case_events حسب نیاز؛ وضعیت وسیله محاسباتی است |
| تحویل | reservations با status=DELIVERED و فیلدهای تحویل؛ بستن پرونده و مسئولیت و ثبت رویداد |
| تکرار عملیات | operation_requests برای نتیجه موفق و کلید ثابت عملیات |

## خاتمه پرونده

closure_type برای تحویل DELIVERED و برای بستن بدون تحویل WITHOUT_DELIVERY است. closed_at هنگام بستن الزامی است. closure_reason برای WITHOUT_DELIVERY غیرخالی و برای DELIVERED تهی است. پیش از بسته شدن هر سه فیلد تهی هستند. فیلد closure_reason_code در نسخه جدید وجود ندارد. لغو رزرو فعال هنگام بستن بدون تحویل و پایان مسئولیت باید در تراکنش هماهنگ شوند؛ جزئیات مجوز بستن توسط مسافر نیازمند تصمیم تیم است.

## کنترل‌ها

### users

role IN (PASSENGER, OPERATOR)؛ username و full_name غیرخالی؛ سیاست نرمال‌سازی نام کاربری با تیم. | UNIQUE(username)

### vehicles

خودرو با id تطبیق داده شود؛ مدل و رنگ کلید هویت نیستند. | INDEX(vehicle_identifier) در صورت نیاز

### trips

ended_at >= started_at در صورت وجود؛ نقش passenger_id در سرویس کنترل شود. | UQ(id, passenger_id)؛ INDEX(passenger_id, ended_at)؛ INDEX(vehicle_id, ended_at)

### item_categories

دسته OTHER برای سایر؛ در فرم نام وسیله الزامی است. | UNIQUE(code)

### cases

status: AI_ACTIVE / WAITING_FOR_OPERATOR / IN_PROGRESS / CLOSED؛ قبل تخصیص مسئول NULL؛ در IN_PROGRESS اجباری؛ CLOSED دارای closed_at و closure_type؛ WITHOUT_DELIVERY دلیل غیرخالی، DELIVERED دلیل NULL. قبل بسته شدن سه فیلد بستن NULL. revision >= 0. | UQ(tracking_code)؛ FK(trip_id, passenger_id) → trips(id, passenger_id)؛ INDEX(passenger_id, created_at)؛ INDEX(status, current_operator_id, category_id)

### messages

sender_type: PASSENGER / AI / OPERATOR / SYSTEM؛ status: PENDING / STREAMING / COMPLETED / FAILED / CANCELLED. پیام انسانی یا سیستمی COMPLETED با متن غیرخالی؛ completed_at فقط در COMPLETED. AI باید به سؤال همان پرونده اشاره کند؛ سایر senderها reply_to=NULL. | UQ(case_id,idempotency_key)؛ UQ(case_id,sequence_no)؛ UQ(id,case_id)؛ FK(reply_to_message_id,case_id) → messages(id,case_id)؛ یک AI فعال در هر پرونده (شاخص جزئی)

### case_assignments

ended_at و end_reason هر دو NULL یا هر دو مقدار؛ ended_at >= assigned_at؛ پایان با TRANSFERRED یا CLOSED. مسئول فعال با cases.current_operator_id یکی باشد. | UQ(case_id) WHERE ended_at IS NULL؛ INDEX(case_id, assigned_at)

### case_internal_notes

هر دو کارشناس مجاز می‌توانند یادداشت بنویسند؛ ویرایش یا حذف در MVP ارائه نشود مگر با تصمیم تیم. | INDEX(case_id, created_at)

### case_events

actor_type: PASSENGER / OPERATOR / SYSTEM؛ عامل انسانی غیرNULL؛ SYSTEM بدون کاربر. رویدادها فقط INSERT؛ نه UPDATE/DELETE در عملیات عادی. | INDEX(case_id, created_at)

### llm_runs

purpose CHAT/SUMMARY؛ status QUEUED/RUNNING/COMPLETED/STOPPED/FAILED. attempt_no >= 1؛ توکن غیرمنفی؛ SUMMARY پیام محرک/پاسخ NULL و source_hash اجباری؛ CHAT محرک اجباری و source_hash NULL. SUMMARY input_tokens <= 180 در صورت مقدار. | UQ(request_key)؛ UQ(response_message_id)؛ UQ(id,case_id)؛ FK مرکب هر مرجع پیام با case_id؛ INDEX(case_id,purpose,created_at)

### chat_summaries

DRAFT/APPROVED/REJECTED؛ DRAFT reviewed_by=NULL؛ در تأیید/رد اجباری. edit_version >= 1؛ run باید SUMMARY و COMPLETED باشد؛ source_hash برابر run. تازگی از hash چت محاسبه می‌شود؛ STALE ستون یا وضعیت ذخیره‌شده نیست. | UQ(run_id)؛ FK(run_id,case_id) → llm_runs(id,case_id)؛ INDEX(case_id,created_at)

### found_items

merged_into_id != id؛ جلوگیری از چرخه و ادغام نامعتبر در سرویس تحت قفل؛ version >= 1. وضعیت AVAILABLE/RESERVED/DELIVERED از reservations ریشه محاسبه شود. | INDEX(vehicle_id,category_id)؛ INDEX(merged_into_id)

### driver_reports

found_location و private_marker غیرخالی؛ کدها و گزارش‌ها حذف نشوند. نشانه خصوصی هرگز در DTO مسافر یا prompt قرار نگیرد. | UQ(tracking_code)؛ INDEX(item_id,found_at)

### item_events

ITEM_CREATED / REPORT_EDITED / ITEMS_MERGED؛ در ادغام related_item_id اجباری و report_id NULL؛ در ثبت/اصلاح report_id اجباری. append-only. | INDEX(item_id,created_at)؛ INDEX(related_item_id)

### reservations

ACTIVE/CANCELLED/DELIVERED؛ فعال همه فیلدهای لغو و تحویل NULL؛ لغوشده سه فیلد لغو اجباری، تحویل NULL؛ تحویل‌شده دو فیلد تحویل اجباری، لغو NULL. دلیل رزرو/لغو غیرخالی؛ زمان پایان >= reserved_at. | UQ(item_id) WHERE status IN (ACTIVE,DELIVERED)؛ UQ(case_id) WHERE status=ACTIVE (پیشنهاد MVP)؛ INDEX(case_id,reserved_at)

### operation_requests

result_code 200 تا 299؛ فقط نتیجه موفق در همان تراکنش ثبت شود. target_id چندریختی است و FK مستقیم ندارد؛ نوع و هویت در سرویس کنترل شود. تکرار کلید با hash متفاوت 409. | UQ(actor_user_id,operation,request_key)

## تصمیم‌های باز و حدود پیاده‌سازی

- محدودیت یک رزرو فعال برای هر پرونده در DBML به عنوان پیشنهاد MVP آمده است.
- سیاست نرمال‌سازی username و امکان ویرایش/حذف یادداشت نیازمند تصمیم تیم است.
- جزئیات مجوزها، تراکنش‌ها و توقف استریم هنگام پذیرش باید در سرویس نهایی شوند؛ یادداشت داخلی و نشانه خصوصی نباید به مسافر یا مدل ارسال شوند.
- مدل فقط نقش‌های PASSENGER و OPERATOR دارد. جدول مستقل توکن احراز هویت در این نسخه تعریف نشده است.
