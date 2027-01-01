import { useCallback, useState } from "react";
import { Heading, Loading, Message, Notice } from "../../components/Feedback";
import type { Report, Service } from "../../services/contracts";
import { useRead } from "../../services/useRead";

const statuses = {
  AI_ACTIVE: "ثبت شده",
  WAITING_FOR_AGENT: "در انتظار بررسی",
  IN_PROGRESS: "در حال بررسی",
  CLOSED: "بسته شده",
};
const priority = { NORMAL: "عادی", HIGH: "زیاد", URGENT: "فوری" };
const time = new Intl.DateTimeFormat("fa-IR", {
  day: "numeric",
  month: "long",
  hour: "2-digit",
  minute: "2-digit",
});
export const faNumber = (s: string) => s.replace(/[0-9]/g, (d) => "۰۱۲۳۴۵۶۷۸۹"[Number(d)]);

function Rows({ items, support }: { items: Report[]; support: boolean }) {
  return (
    <table className="mt-6 block w-full text-right lg:mt-12 lg:table lg:table-fixed lg:overflow-hidden lg:rounded-[18px] lg:bg-white">
      <thead className="sr-only text-[15px] text-muted lg:not-sr-only">
        <tr>
          {["شماره", "عنوان گزارش", "دسته", support ? "اولویت" : "زمان ثبت", "وضعیت"].map(
            (title, i) => (
              <th
                key={title}
                scope="col"
                className={`px-6 py-6 font-medium ${i === 0 ? "w-[14%]" : i === 1 ? "w-[26%]" : ""}`}
              >
                {title}
              </th>
            ),
          )}
        </tr>
      </thead>
      <tbody className="grid gap-3 lg:table-row-group">
        {items.map((row) => (
          <tr
            key={row.id}
            className="grid grid-cols-[auto_1fr_auto] items-center gap-x-2 gap-y-2 rounded-[14px] bg-paper p-4 text-sm lg:table-row lg:border-t lg:border-line lg:bg-white lg:text-base lg:*:px-6 lg:*:py-7"
          >
            <td className="row-start-2 text-muted lg:text-ink">
              <span className="lg:hidden">شماره </span>
              <bdi>{faNumber(row.case_number)}</bdi>
            </td>
            <td className="col-span-3 row-start-1 text-[17px] font-bold lg:text-base">
              <bdi>{row.title}</bdi>
            </td>
            <td className="col-span-2 row-start-2 text-muted lg:text-ink">
              <span className="lg:hidden">·　</span>
              {row.item.category}
            </td>
            <td
              className={`col-span-2 col-start-2 row-start-3 border-t border-line pt-3 text-left lg:border-0 lg:text-right ${support && row.priority !== "NORMAL" ? "text-amber-ink" : "text-muted"}`}
            >
              {support ? (
                <>
                  <span className="lg:hidden">اولویت </span>
                  {priority[row.priority]}
                </>
              ) : (
                <time dateTime={row.created_at}>{time.format(new Date(row.created_at))}</time>
              )}
            </td>
            <td className="col-start-1 row-start-3 border-t border-line pt-3 lg:border-0">
              <span
                className={`badge min-w-24 lg:min-w-32 ${row.status === "CLOSED" ? "bg-line text-muted" : ""}`}
              >
                {statuses[row.status]}
              </span>
            </td>
          </tr>
        ))}
      </tbody>
    </table>
  );
}

type Props = {
  service: Service;
  support: boolean;
  onExpired: () => void;
  onCreate: () => void;
  receipt?: Report;
  onReturn?: () => void;
  onFound?: () => void;
};

export function ReportList({
  service,
  support,
  onExpired,
  onCreate,
  receipt,
  onReturn,
  onFound,
}: Props) {
  const [history, setHistory] = useState<string[]>([]);
  const cursor = history.at(-1);
  const query = useCallback(
    () => (support ? service.supportList(cursor) : service.list(cursor)),
    [service, support, cursor],
  );
  const { state, retry } = useRead(query, onExpired);
  const heading = support ? "گزارش‌های مسافران" : "گزارش‌های من";
  const back = onReturn && (
    <button type="button" className="secondary" onClick={onReturn}>
      بازگشت به گزارش در انتظار تأیید
    </button>
  );

  if (!state.loading && "error" in state) {
    const denied = state.error === "DENIED" || state.error === "NOT_FOUND";
    return (
      <Message
        label={!denied && state.requestId ? `شناسه پیگیری ${faNumber(state.requestId)}` : undefined}
        title={denied ? "این صفحه در دسترس نیست" : receipt ? "فهرست باز نشد" : "فهرست بارگذاری نشد"}
        detail={
          state.error === "STALE"
            ? "نسخه دریافتی قدیمی است. فهرست را دوباره دریافت کنید."
            : denied
              ? "دسترسی به این فهرست ممکن نیست. حساب خود را بررسی کنید."
              : receipt
                ? `گزارش شما با شماره ${faNumber(receipt.case_number)} ثبت شد. فقط دریافت فهرست را دوباره امتحان کنید.`
                : "ارتباط با سامانه برقرار نشد. چند لحظه دیگر دوباره تلاش کنید."
        }
      >
        <button type="button" className="primary" onClick={retry}>
          {denied ? "بررسی دوباره دسترسی" : receipt ? "دریافت دوباره فهرست" : "تلاش دوباره"}
        </button>
        {cursor && (
          <button type="button" className="secondary" onClick={() => setHistory([])}>
            بازگشت به صفحه اول
          </button>
        )}
        {back}
      </Message>
    );
  }

  const page = state.loading ? undefined : state.data;
  const empty = page?.items.length === 0 && !page.next_cursor && !cursor;
  const action = support ? "به‌روزرسانی فهرست" : empty ? "ثبت اولین گزارش" : "ثبت گزارش جدید";
  const mainAction = back ?? (
    <button
      type="button"
      className={support ? "secondary" : "primary"}
      onClick={support ? retry : onCreate}
    >
      {action}
    </button>
  );
  return (
    <section className="mt-6 lg:mt-14">
      <div className="grid items-center gap-6 lg:grid-cols-[1fr_220px]">
        <div>
          <Heading>{heading}</Heading>
          <p className="mt-2 text-muted">
            {support ? "گزارش‌های در دسترس شما برای بررسی" : "وضعیت گزارش‌های خود را اینجا ببینید."}
          </p>
        </div>
        {!empty && !state.loading && (
          <div className="grid gap-2">
            {mainAction}
            {onFound && page?.items.length ? (
              <button type="button" className="link" onClick={onFound}>
                گزارشم را پیدا کردم
              </button>
            ) : null}
          </div>
        )}
      </div>
      {state.loading && <Loading>در حال دریافت گزارش‌ها…</Loading>}
      {empty && (
        <div className="panel mx-auto mt-14 max-w-xl text-center">
          <span className="inline-grid size-20 place-items-center rounded-full bg-mint text-2xl text-action">
            ۰
          </span>
          <h2 className="mt-5 text-[22px] font-bold">
            {support ? "گزارشی برای نمایش نیست" : "هنوز گزارشی ثبت نکرده‌اید"}
          </h2>
          <p className="mx-auto mt-3 max-w-[340px] text-muted">
            {support
              ? "در حال حاضر گزارشی در فهرست شما نیست. می‌توانید فهرست را به‌روز کنید."
              : "اگر وسیله‌ای در خودرو جا گذاشته‌اید، برای پیگیری آن یک گزارش ثبت کنید."}
          </p>
          <div className="mt-8 grid">{mainAction}</div>
        </div>
      )}
      {page && !empty && (
        <>
          <Rows support={support} items={page.items} />
          <div className="mt-5 flex flex-wrap justify-end gap-3 *:grow lg:*:min-w-48 lg:*:grow-0">
            {cursor && (
              <button
                type="button"
                className="secondary"
                onClick={() => setHistory(history.slice(0, -1))}
              >
                بازگشت به صفحه قبل
              </button>
            )}
            {page.next_cursor && (
              <button
                type="button"
                className="secondary"
                onClick={() => {
                  if (page.next_cursor) setHistory([...history, page.next_cursor]);
                }}
              >
                صفحه بعد
              </button>
            )}
          </div>
        </>
      )}
      {onReturn && <Notice warning>نبودن گزارش در این فهرست به معنی ثبت نشدن آن نیست.</Notice>}
    </section>
  );
}
