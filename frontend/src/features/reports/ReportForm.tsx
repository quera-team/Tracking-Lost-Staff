import { useState, type FormEvent } from "react";
import { Heading, Notice } from "../../components/Feedback";
import { useRead } from "../../services/useRead";
import type { Service } from "../../services/contracts";
import { validate, type Draft } from "./draft";

type Props = {
  service: Service;
  draft: Draft;
  busy: boolean;
  issue: string;
  onChange: (next: Draft) => void;
  onExpired: () => void;
  onTrip: () => void;
  onSubmit: () => void;
};

export function ReportForm({
  service,
  draft,
  busy,
  issue,
  onChange,
  onExpired,
  onTrip,
  onSubmit,
}: Props) {
  const { state, retry } = useRead(service.categories, onExpired);
  const [checked, setChecked] = useState(false);
  const errors = validate(draft);
  if ("data" in state && draft.category_id && !state.data.some((c) => c.id === draft.category_id))
    errors.category_id = "این دسته دیگر موجود نیست. دسته دیگری انتخاب کنید.";

  function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (busy || !("data" in state)) return;
    setChecked(true);
    const first = Object.entries(errors).find(([, message]) => message);
    if (first) {
      event.currentTarget.querySelector<HTMLElement>(`[name="${first[0]}"]`)?.focus();
      return;
    }
    onSubmit();
  }

  function feedback(field: keyof typeof errors) {
    const invalid = checked && !!errors[field];
    return { "aria-invalid": invalid, "aria-describedby": invalid ? `${field}-error` : undefined };
  }

  const tripLabel = draft.trip ? `از ${draft.trip.route}` : "بدون سفر";
  return (
    <section className="mt-6 lg:mt-10">
      <h2 className="mb-8 hidden text-[28px] font-bold lg:block">ثبت گزارش جدید</h2>
      <div className="grid gap-x-7 lg:grid-cols-[minmax(0,1fr)_348px]">
        <form id="report" onSubmit={submit} className="panel lg:col-start-1 lg:row-start-1">
          <div className="mb-3 h-1 rounded bg-action lg:hidden" />
          <p className="mb-4 text-sm font-medium text-action lg:w-fit lg:min-w-[150px] lg:text-center lg:rounded-lg lg:bg-mint lg:px-3 lg:py-1">
            مرحله ۲ از ۲<span className="lg:hidden">　/　مشخصات وسیله</span>
          </p>
          <Heading>چه وسیله‌ای جا گذاشتید؟</Heading>
          <div className="mt-5 flex items-center justify-between gap-2 rounded-xl bg-paper px-3 py-1.5 lg:hidden">
            <p className="text-sm">{tripLabel}</p>
            <button type="button" disabled={busy} className="link shrink-0" onClick={onTrip}>
              تغییر سفر
            </button>
          </div>
          <fieldset
            disabled={busy}
            className="mt-6 grid gap-5 lg:grid-cols-[1fr_43%] lg:[reading-flow:grid-rows]"
          >
            <div className="lg:col-start-2 lg:row-start-1">
              <label className="field" htmlFor="category">
                دسته وسیله
              </label>
              <select
                id="category"
                name="category_id"
                value={draft.category_id}
                disabled={!("data" in state)}
                {...feedback("category_id")}
                onChange={(e) => onChange({ ...draft, category_id: e.target.value })}
              >
                <option value="">{state.loading ? "در حال دریافت دسته‌ها…" : "انتخاب دسته"}</option>
                {"data" in state &&
                  state.data.map((c) => (
                    <option key={c.id} value={c.id}>
                      {c.title}
                    </option>
                  ))}
              </select>
              {checked && errors.category_id && (
                <p className="mt-1 text-sm text-danger" id="category_id-error">
                  {errors.category_id}
                </p>
              )}
            </div>
            <div className="lg:col-start-1 lg:row-start-1">
              <label className="field" htmlFor="title">
                عنوان گزارش
              </label>
              <input
                id="title"
                name="title"
                value={draft.title}
                {...feedback("title")}
                onChange={(e) => onChange({ ...draft, title: e.target.value })}
              />
              {checked && errors.title && (
                <p id="title-error" className="mt-1 text-sm text-danger">
                  {errors.title}
                </p>
              )}
            </div>
            <div className="lg:col-span-2">
              <label className="field" htmlFor="description">
                توضیحات
              </label>
              <textarea
                id="description"
                maxLength={service.descriptionLimit}
                name="description"
                rows={3}
                className="min-h-[108px]"
                value={draft.description}
                {...feedback("description")}
                onChange={(e) => onChange({ ...draft, description: e.target.value })}
              />
              {checked && errors.description && (
                <p id="description-error" className="mt-1 text-sm text-danger">
                  {errors.description}
                </p>
              )}
              {service.descriptionLimit && (
                <p className="text-sm text-muted">
                  {draft.description.length.toLocaleString("fa-IR")} از{" "}
                  {service.descriptionLimit.toLocaleString("fa-IR")} نویسه
                </p>
              )}
              <p className="mt-2 text-sm text-muted">شماره کارت، رمز یا اطلاعات حساس را ننویسید.</p>
            </div>
          </fieldset>
          <div className="mt-7 grid gap-4">
            {issue && <Notice>{issue}</Notice>}
            {"error" in state || ("data" in state && !state.data.length) ? (
              <>
                <Notice>
                  دسته‌ها بارگذاری نشدند. برای ثبت گزارش، فهرست دسته‌ها را دوباره دریافت کنید.
                </Notice>
                <button type="button" className="primary" onClick={retry}>
                  دریافت دوباره دسته‌ها
                </button>
              </>
            ) : (
              <button
                type="submit"
                disabled={busy || state.loading}
                aria-live="polite"
                className="primary lg:w-[218px] lg:justify-self-end"
              >
                {busy ? "در حال ارسال گزارش…" : "ثبت گزارش"}
              </button>
            )}
          </div>
        </form>
        <aside className="panel hidden self-start lg:block">
          <h2 className="border-b border-line pb-5 text-lg font-bold">سفر انتخابی</h2>
          {draft.trip && (
            <time className="mt-5 block text-muted" dateTime={draft.trip.started_at}>
              {new Date(draft.trip.started_at).toLocaleString("fa-IR", {
                day: "numeric",
                month: "long",
                hour: "2-digit",
                minute: "2-digit",
              })}
            </time>
          )}
          <p className="mt-3 font-medium">{tripLabel}</p>
          <button type="button" className="secondary mt-9 w-full" onClick={onTrip} disabled={busy}>
            تغییر سفر
          </button>
        </aside>
      </div>
    </section>
  );
}
