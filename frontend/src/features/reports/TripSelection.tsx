import { Heading, Loading, Notice } from "../../components/Feedback";
import type { Service, Trip } from "../../services/contracts";
import { useRead } from "../../services/useRead";
import { useState } from "react";

type Props = {
  service: Service;
  selected?: Trip;
  onNext: (trip?: Trip) => void;
  onBack: () => void;
  onExpired: () => void;
};

export function TripSelection({ service, selected, onNext, onBack, onExpired }: Props) {
  const { state, retry } = useRead(service.trips, onExpired);
  const [id, setId] = useState(selected?.id);
  const trips = "data" in state ? state.data : [];
  const current = trips.find((trip) => trip.id === id) ?? trips[0];
  return (
    <section className="panel mx-auto mt-6 max-w-[640px] lg:mt-24">
      <div aria-hidden="true" className="mb-3 flex gap-2 lg:hidden">
        <span className="h-1 flex-1 rounded bg-action" />
        <span className="h-1 flex-1 rounded bg-line" />
      </div>
      <p className="mb-4 text-sm font-medium text-action">مرحله ۱ از ۲　/　انتخاب سفر</p>
      <Heading>کدام سفر بود؟</Heading>
      <p className="mt-2 text-muted">سفری را انتخاب کنید که وسیله در آن جا مانده است.</p>
      <div className="mt-8 grid gap-4">
        {state.loading ? (
          <Loading>در حال دریافت سفرها…</Loading>
        ) : "error" in state ? (
          <>
            <Notice>
              {state.error === "NOT_FOUND" || state.error === "DENIED"
                ? "فهرست سفرها در دسترس نیست. فعلاً امکان ثبت گزارش وجود ندارد."
                : "سفرها بارگذاری نشدند. دوباره تلاش کنید."}
            </Notice>
            <button type="button" className="primary" onClick={retry}>
              تلاش دوباره
            </button>
          </>
        ) : current ? (
          <>
            {trips.map((trip) => (
              <label
                key={trip.id}
                className="relative cursor-pointer rounded-2xl border border-line p-5 has-checked:border-action has-checked:ring-1 has-checked:ring-action has-focus-visible:outline-2"
              >
                <input
                  className="sr-only"
                  type="radio"
                  name="trip"
                  checked={current.id === trip.id}
                  onChange={() => setId(trip.id)}
                />
                <span className="flex flex-wrap items-center justify-between gap-3 border-b border-line pb-4">
                  <time dateTime={trip.started_at} className="font-bold">
                    {new Date(trip.started_at).toLocaleString("fa-IR", {
                      day: "numeric",
                      month: "long",
                      hour: "2-digit",
                      minute: "2-digit",
                    })}
                  </time>
                  {current.id === trip.id && <span className="badge">انتخاب شده</span>}
                </span>
                <span className="mt-4 block">از {trip.route}</span>
              </label>
            ))}
            <button type="button" className="primary mt-5" onClick={() => onNext(current)}>
              ادامه و ثبت مشخصات
            </button>
          </>
        ) : (
          <>
            <Notice warning>
              برای این حساب سفری پیدا نکردیم. می‌توانید فهرست را دوباره بررسی کنید.
            </Notice>
            <button type="button" className="secondary" onClick={retry}>
              بررسی دوباره سفرها
            </button>
            {service.tripRequired === false && (
              <button type="button" className="link" onClick={() => onNext()}>
                ادامه بدون انتخاب سفر
              </button>
            )}
          </>
        )}
        <button type="button" className="subtle" onClick={onBack}>
          بازگشت به گزارش‌ها
        </button>
      </div>
    </section>
  );
}
