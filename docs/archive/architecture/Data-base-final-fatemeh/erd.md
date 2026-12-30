# ERD — روابط جداول

مرجع قابل ویرایش: [ERD.dbml](ERD.dbml). جزئیات فیلدها: [فرهنگ داده‌ها](data-dictionary.md). روابط مرکب در برچسب‌ها حفظ شده‌اند.

```mermaid
erDiagram
    users ||--o{ trips : "passenger_id"
    vehicles ||--o{ trips : "vehicle_id"
    users ||--o{ cases : "passenger_id"
    item_categories ||--o{ cases : "category_id"
    users o|--o{ cases : "current_operator_id"
    cases ||--o{ messages : "case_id"
    users o|--o{ messages : "sender_user_id"
    cases ||--o{ case_assignments : "case_id"
    users ||--o{ case_assignments : "operator_id"
    users o|--o{ case_assignments : "assigned_by"
    cases ||--o{ case_internal_notes : "case_id"
    users ||--o{ case_internal_notes : "operator_id"
    cases ||--o{ case_events : "case_id"
    users o|--o{ case_events : "actor_user_id"
    cases ||--o{ llm_runs : "case_id"
    cases ||--o{ chat_summaries : "case_id"
    users o|--o{ chat_summaries : "edited_by"
    users o|--o{ chat_summaries : "reviewed_by"
    vehicles ||--o{ found_items : "vehicle_id"
    item_categories ||--o{ found_items : "category_id"
    found_items o|--o{ found_items : "merged_into_id"
    found_items ||--o{ driver_reports : "item_id"
    users ||--o{ driver_reports : "operator_id"
    found_items ||--o{ item_events : "item_id"
    found_items o|--o{ item_events : "related_item_id"
    driver_reports o|--o{ item_events : "report_id"
    users ||--o{ item_events : "actor_user_id"
    cases ||--o{ reservations : "case_id"
    found_items ||--o{ reservations : "item_id"
    users ||--o{ reservations : "reserved_by"
    users o|--o{ reservations : "cancelled_by"
    users o|--o{ reservations : "delivered_by"
    users ||--o{ operation_requests : "actor_user_id"
    trips ||--o{ cases : "(trip_id, passenger_id)"
    messages o|--o{ messages : "(reply_to_message_id, case_id)"
    messages o|--o{ llm_runs : "(trigger_message_id, case_id)"
    messages o|--o| llm_runs : "(response_message_id, case_id)"
    llm_runs ||--o| chat_summaries : "(run_id, case_id)"
```

`operation_requests.target_id` مرجع عمومی است و FK مستقیم ندارد. قیود جزئی در فرهنگ داده‌ها آمده‌اند.
