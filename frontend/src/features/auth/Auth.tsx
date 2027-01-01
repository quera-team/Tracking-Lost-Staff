import { useState, type FormEvent } from "react";
import { errorCode, type Service, type User } from "../../services/contracts";
import { Heading, Message, Notice } from "../../components/Feedback";

type Props = { service: Service; expired: boolean; onLogin: (user: User) => void };

export function Auth({ service, expired, onLogin }: Props) {
  const [mode, setMode] = useState<"login" | "signup" | "registered">("login");
  const [pending, setPending] = useState(false);
  const [error, setError] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const signup = mode === "signup";

  function switchMode() {
    setError("");
    setEmail("");
    setPassword("");
    setMode(signup ? "login" : "signup");
  }

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (pending) return;
    const display_name = String(new FormData(event.currentTarget).get("name") ?? "").trim();
    if (signup && (password.length < 8 || password.length > 128)) {
      setError("رمز عبور باید بین ۸ و ۱۲۸ نویسه باشد.");
      return;
    }
    if (signup && !display_name) {
      event.currentTarget.querySelector<HTMLInputElement>('[name="name"]')?.focus();
      setError("نام و نام خانوادگی را بنویسید.");
      return;
    }
    const invalid = event.currentTarget.querySelector<HTMLInputElement>("input:invalid");
    if (invalid) {
      invalid.focus();
      setError(invalid.type === "email" ? "ایمیل را به‌درستی وارد کنید." : "رمز عبور را وارد کنید.");
      return;
    }
    setPending(true);
    setError("");
    try {
      if (signup) {
        await service.register({ email, password, display_name });
        setPassword("");
        setMode("registered");
      } else {
        const user = await service.login({ email, password });
        if (!user.is_active || !["PASSENGER", "SUPPORT_AGENT"].includes(user.role)) {
          service.logout();
          setError("ورود به این صفحه ممکن نیست.");
          return;
        }
        onLogin(user);
      }
    } catch (error) {
      setPassword("");
      const code = errorCode(error);
      setError(
        code === "LIMITED"
          ? "تعداد درخواست‌ها زیاد است. کمی بعد دوباره تلاش کنید."
          : code === "UNAVAILABLE"
            ? "ارتباط با سامانه برقرار نشد. دوباره تلاش کنید."
            : signup
              ? "ساخت حساب انجام نشد. اطلاعات را بررسی و دوباره تلاش کنید."
              : "ایمیل یا رمز عبور درست نیست. اطلاعات ورود را بررسی کنید.",
      );
    } finally {
      setPending(false);
    }
  }

  if (mode === "registered")
    return (
      <Message
        label="موفق"
        title="حساب شما ساخته شد"
        detail="برای ثبت اولین گزارش، با ایمیل و رمز عبور خود وارد شوید."
      >
        <button type="button" className="primary" onClick={() => setMode("login")}>
          ورود به حساب
        </button>
      </Message>
    );

  return (
    <section className="mx-auto mt-12 grid max-w-[910px] rounded-3xl bg-white lg:mt-[65px] lg:min-h-[610px] lg:grid-cols-[1fr_43.74%]">
      <form noValidate onSubmit={submit} className="px-0 lg:px-[55px] lg:py-14">
        <Heading key={mode}>{signup ? "ساخت حساب مسافر" : "ورود به حساب"}</Heading>
        <p className="mt-2 text-muted">
          {signup
            ? "برای ثبت و پیگیری گزارش، حساب بسازید."
            : "با حساب مسافر یا پشتیبانی وارد شوید."}
        </p>
        {error && (
          <div className="mt-5">
            <Notice>{error}</Notice>
          </div>
        )}
        {!error && expired && !signup && (
          <div className="mt-5">
            <Notice warning>نشست شما پایان یافت. برای ادامه با همان حساب وارد شوید.</Notice>
          </div>
        )}
        <fieldset
          disabled={pending}
          className={`grid gap-4 ${signup || error || expired ? "mt-5" : "mt-12"}`}
        >
          {signup && (
            <label>
              <span className="field">نام و نام خانوادگی</span>
              <input name="name" maxLength={255} required autoComplete="name" />
            </label>
          )}
          <label>
            <span className="field">ایمیل</span>
            <input
              type="email"
              dir="ltr"
              required
              autoComplete="username"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
            />
          </label>
          <label>
            <span className="field">رمز عبور</span>
            <input
              type="password"
              dir="ltr"
              autoComplete={signup ? "new-password" : "current-password"}
              required
              value={password}
              onChange={(e) => setPassword(e.target.value)}
            />
          </label>
          <button className="primary mt-2" type="submit">
            {pending ? "در حال بررسی…" : signup ? "ساخت حساب" : "ورود"}
          </button>
          <button className="subtle" type="button" onClick={switchMode}>
            {signup ? "حساب دارید؟ وارد شوید" : "ساخت حساب مسافر"}
          </button>
        </fieldset>
      </form>
      <aside className="hidden rounded-3xl bg-brand px-10 pt-36 text-white lg:block">
        <h2 className="text-[25px] font-bold">پیگیری وسایل جامانده</h2>
        <ol className="mt-14 grid gap-9">
          {[
            "سفر خود را انتخاب کنید.",
            "مشخصات وسیله را بنویسید.",
            "وضعیت را در گزارش‌ها ببینید.",
          ].map((step, i) => (
            <li key={step} className="flex items-center gap-5">
              <span aria-hidden="true" className="badge w-10 bg-[#8de6d1]">
                {(i + 1).toLocaleString("fa-IR")}
              </span>
              {step}
            </li>
          ))}
        </ol>
      </aside>
    </section>
  );
}
