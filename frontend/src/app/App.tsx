import { useCallback, useRef, useState } from "react";
import { Message } from "../components/Feedback";
import { Auth } from "../features/auth/Auth";
import { ReportForm } from "../features/reports/ReportForm";
import { ReportList, faNumber } from "../features/reports/ReportList";
import { TripSelection } from "../features/reports/TripSelection";
import { emptyDraft, prepare, type Draft } from "../features/reports/draft";
import {
  errorCode,
  type Report,
  type Service,
  type Submission,
  type User,
} from "../services/contracts";

type View = "list" | "trip" | "form" | "receipt" | "unknown" | "check" | "conflict" | "denied";

export function App({ service }: { service: Service }) {
  const [user, setUser] = useState<User>();
  const [view, setView] = useState<View>("list");
  const [draft, setDraft] = useState<Draft>(emptyDraft);
  const [issue, setIssue] = useState("");
  const [busy, setBusy] = useState(false);
  const [receipt, setReceipt] = useState<Report>();
  const [expiredId, setExpiredId] = useState<string>();
  const request = useRef<Submission | undefined>(undefined);
  const sending = useRef(false);
  const support = user?.role === "SUPPORT_AGENT";

  function reset() {
    setDraft(emptyDraft);
    request.current = undefined;
    setReceipt(undefined);
    setIssue("");
    setView("list");
  }

  // Retain pending work in memory only for re-authentication as the same user.
  const expire = useCallback(() => {
    service.logout();
    setExpiredId(user?.id);
    setUser(undefined);
  }, [service, user]);

  function login(next: User) {
    if (next.id !== expiredId) reset();
    setExpiredId(undefined);
    setUser(next);
  }

  function logout() {
    service.logout();
    setUser(undefined);
    setExpiredId(undefined);
    reset();
  }

  function changeDraft(next: Draft) {
    setIssue("");
    request.current = undefined;
    setDraft(next);
  }

  async function send() {
    if (sending.current || !user || support) return;
    sending.current = true;
    setBusy(true);
    setIssue("");
    // TODO(D-016): apply the approved replay window. Never invent a new key after a timeout.
    try {
      request.current ??= prepare(draft);
      const result = await service.submit(request.current);
      setReceipt(result);
      setDraft(emptyDraft);
      request.current = undefined;
      setView("receipt");
    } catch (error) {
      switch (errorCode(error)) {
        case "EXPIRED":
          expire();
          break;
        case "CONFLICT":
          setView("conflict");
          break;
        case "DENIED":
        case "NOT_FOUND":
          setView("denied");
          break;
        case "VALIDATION":
          setIssue("اطلاعات گزارش را بررسی و دوباره تلاش کنید.");
          setView("form");
          break;
        case "LIMITED":
          setIssue("تعداد درخواست‌ها زیاد است. کمی بعد دوباره تلاش کنید.");
          setView("form");
          break;
        default:
          setView("unknown");
      }
    } finally {
      sending.current = false;
      setBusy(false);
    }
  }

  function content() {
    if (!user) return <Auth service={service} expired={!!expiredId} onLogin={login} />;
    if (support || view === "list" || view === "check")
      return (
        <ReportList
          service={service}
          support={support}
          onExpired={expire}
          onCreate={() => {
            setReceipt(undefined);
            setView("trip");
          }}
          receipt={receipt}
          onFound={view === "check" ? reset : undefined}
          onReturn={view === "check" ? () => setView("unknown") : undefined}
        />
      );
    switch (view) {
      case "trip":
        return (
          <TripSelection
            service={service}
            selected={draft.trip}
            onExpired={expire}
            onBack={() => setView("list")}
            onNext={(trip) => {
              if (trip?.id !== draft.trip?.id) changeDraft({ ...draft, trip });
              setView("form");
            }}
          />
        );
      case "form":
        return (
          <ReportForm
            service={service}
            draft={draft}
            busy={busy}
            issue={issue}
            onExpired={expire}
            onChange={changeDraft}
            onTrip={() => setView("trip")}
            onSubmit={send}
          />
        );
      case "receipt":
        return (
          receipt && (
            <Message
              title="گزارش شما ثبت شد"
              label="ثبت موفق"
              detail="وضعیت این گزارش را در «گزارش‌های من» ببینید."
            >
              <div className="mb-4 rounded-2xl bg-paper p-5">
                <p className="text-sm text-muted">شماره گزارش</p>
                <strong className="block text-[34px] text-brand">
                  {faNumber(receipt.case_number)}
                </strong>
                <p className="mt-3 border-t border-line pt-3 font-medium">
                  <bdi>{receipt.title}</bdi>
                </p>
              </div>
              <button type="button" className="primary" onClick={() => setView("list")}>
                مشاهده گزارش‌های من
              </button>
            </Message>
          )
        );
      case "unknown":
        return (
          <Message
            title="نتیجه ارسال مشخص نیست"
            detail="ممکن است گزارش ثبت شده باشد. ابتدا فهرست گزارش‌ها را بررسی کنید."
          >
            <button
              type="button"
              disabled={busy}
              className="primary"
              onClick={() => setView("check")}
            >
              بررسی گزارش‌های من
            </button>
            <button type="button" disabled={busy} className="secondary" onClick={send}>
              {busy ? "در حال ارسال گزارش…" : "تلاش دوباره با همین اطلاعات"}
            </button>
          </Message>
        );
      case "conflict":
        return (
          <Message
            title="ارسال دوباره انجام نشد"
            detail="سامانه درخواست را به دلیل تداخل نپذیرفت. فهرست را بررسی کنید تا گزارش تکراری ثبت نشود."
          >
            <button
              type="button"
              className="primary"
              onClick={() => {
                request.current = undefined;
                setView("list");
              }}
            >
              بررسی گزارش‌های من
            </button>
          </Message>
        );
      case "denied":
        return (
          <Message
            title="این صفحه در دسترس نیست"
            detail="برای ادامه به فهرست گزارش‌های خود برگردید."
          >
            <button type="button" className="primary" onClick={() => setView("list")}>
              بازگشت به گزارش‌ها
            </button>
          </Message>
        );
    }
  }

  return (
    <>
      <header className="border-b border-line bg-white lg:border-0">
        <div className="shell flex min-h-[66px] flex-wrap items-center justify-between gap-2 py-2 lg:min-h-[84px]">
          <strong className="text-[19px] text-brand lg:text-[23px]">وسایل جامانده</strong>
          {user ? (
            <div className="flex items-center gap-2 lg:gap-8">
              <span className="badge lg:min-w-[118px]">{support ? "کارشناس" : "مسافر"}</span>
              <button
                type="button"
                className="link lg:min-w-[115px] lg:rounded-xl lg:bg-paper"
                disabled={busy}
                onClick={logout}
              >
                خروج
              </button>
            </div>
          ) : (
            <span className="badge lg:hidden">پشتیبانی سفر</span>
          )}
        </div>
      </header>
      <main className="shell pb-12">{content()}</main>
    </>
  );
}
