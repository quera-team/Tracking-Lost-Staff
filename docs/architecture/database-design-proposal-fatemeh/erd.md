# ERD — روابط جداول

دیاگرام منطقی؛ جزئیات فیلدها در [فرهنگ داده‌ها](data-dictionary.md) و نسخه قابل ویرایش در [DBML](ERD.dbml) است. رابطه مرکب سفر و مالک آن در DBML مشخص شده است.

```mermaid
erDiagram
    users ||--o{ trips : "passenger_id"
    vehicles ||--o{ trips : "vehicle_id"
    users ||--o{ cases : "passenger_id"
    trips ||--o{ cases : "(trip_id, passenger_id)"
    item_categories ||--o{ cases : "category_id"
    users o|--o{ cases : "current_operator_id"
    cases ||--o{ messages : "case_id"
    users o|--o{ messages : "sender_user_id"
    cases ||--o{ case_internal_notes : "case_id"
    users ||--o{ case_internal_notes : "operator_id"
    cases ||--o{ case_assignments : "case_id"
    users ||--o{ case_assignments : "operator_id"
    users o|--o{ case_assignments : "assigned_by"
    item_categories ||--o{ found_items : "category_id"
    users ||--o{ found_items : "created_by"
    found_items o|--o{ found_item_reports : "found_item_id"
    users ||--o{ found_item_reports : "created_by_operator_id"
    vehicles o|--o{ found_item_reports : "vehicle_id"
    item_categories ||--o{ found_item_reports : "category_id"
    cases ||--o{ case_item_matches : "case_id"
    found_items ||--o{ case_item_matches : "found_item_id"
    users ||--o{ case_item_matches : "created_by_operator_id"
    cases ||--o{ reservations : "case_id"
    found_items ||--o{ reservations : "found_item_id"
    users ||--o{ reservations : "reserved_by_operator_id"
    reservations ||--o{ reservation_events : "reservation_id"
    users ||--o{ reservation_events : "actor_operator_id"
    reservations ||--o| deliveries : "reservation_id"
    cases ||--o| deliveries : "case_id"
    found_items ||--o| deliveries : "found_item_id"
    users ||--o{ deliveries : "delivered_by_operator_id"
    cases ||--o{ case_summaries : "case_id"
    messages o|--o{ case_summaries : "source_message_id"
    users o|--o{ case_summaries : "reviewed_by_operator_id"
    cases ||--o{ case_events : "case_id"
    users o|--o{ case_events : "actor_user_id"
```

`reservations.match_id` ارتباط اختیاری منطقی با تطبیق است؛ نحوه اعمال FK مرکب باید در پیاده‌سازی نهایی شود.
