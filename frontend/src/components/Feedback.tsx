import { useEffect, useRef, type ReactNode } from "react";

export function Heading({ children }: { children: ReactNode }) {
  const heading = useRef<HTMLHeadingElement>(null);
  useEffect(() => {
    heading.current?.focus({ preventScroll: true });
    window.scrollTo(0, 0);
  }, []);
  return (
    <h1 ref={heading} tabIndex={-1}>
      {children}
    </h1>
  );
}

export function Notice({ children, warning = false }: { children: ReactNode; warning?: boolean }) {
  const color = warning ? "bg-[#fff1d8] text-amber-ink" : "bg-[#ffeceb] text-danger";
  return (
    <p role="alert" className={`rounded-xl p-4 text-sm leading-6 ${color}`}>
      {children}
    </p>
  );
}

type MessageProps = {
  title: string;
  detail?: string;
  label?: string;
  children: ReactNode;
};

export function Message({ title, detail, label, children }: MessageProps) {
  return (
    <section className="panel mx-auto mt-24 max-w-[640px] text-center lg:mt-[120px] lg:px-12 lg:py-14">
      {label && <span className="badge mb-7 min-w-[130px]">{label}</span>}
      <Heading>{title}</Heading>
      {detail && <p className="mx-auto mt-4 max-w-md text-muted">{detail}</p>}
      <div className="mx-auto mt-10 grid max-w-[400px] gap-3">{children}</div>
    </section>
  );
}

export function Loading({ children }: { children: ReactNode }) {
  return (
    <p role="status" className="my-9 text-center font-medium text-action">
      {children}
    </p>
  );
}
