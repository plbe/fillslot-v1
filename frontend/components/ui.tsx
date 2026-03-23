"use client";

import {
  ButtonHTMLAttributes,
  InputHTMLAttributes,
  ReactNode,
  SelectHTMLAttributes,
  TextareaHTMLAttributes,
  forwardRef,
} from "react";

function cx(...classes: Array<string | false | null | undefined>): string {
  return classes.filter(Boolean).join(" ");
}

type ButtonVariant = "primary" | "secondary" | "ghost" | "danger";
type ButtonSize = "sm" | "md" | "lg";

const BUTTON_VARIANTS: Record<ButtonVariant, string> = {
  primary:
    "border border-cyan-600 bg-cyan-600 text-white shadow-[0_12px_30px_rgba(14,116,144,0.25)] hover:-translate-y-0.5 hover:bg-cyan-500",
  secondary: "border border-slate-300 bg-white text-slate-800 hover:border-slate-400 hover:bg-slate-50",
  ghost: "border border-transparent bg-transparent text-slate-700 hover:bg-slate-100",
  danger: "border border-rose-600 bg-rose-600 text-white hover:bg-rose-500",
};

const BUTTON_SIZES: Record<ButtonSize, string> = {
  sm: "rounded-lg px-3 py-1.5 text-xs",
  md: "rounded-xl px-4 py-2.5 text-sm",
  lg: "rounded-2xl px-5 py-3 text-sm",
};

export type ButtonProps = ButtonHTMLAttributes<HTMLButtonElement> & {
  variant?: ButtonVariant;
  size?: ButtonSize;
  fullWidth?: boolean;
};

export const Button = forwardRef<HTMLButtonElement, ButtonProps>(function Button(
  { variant = "primary", size = "md", fullWidth = false, className, type = "button", ...props },
  ref,
) {
  return (
    <button
      ref={ref}
      className={cx(
        "inline-flex items-center justify-center gap-2 font-semibold transition focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-cyan-500 focus-visible:ring-offset-2 disabled:cursor-not-allowed disabled:opacity-55",
        BUTTON_VARIANTS[variant],
        BUTTON_SIZES[size],
        fullWidth && "w-full",
        className,
      )}
      type={type}
      {...props}
    />
  );
});

export function Card({
  children,
  className,
  tone = "default",
}: {
  children: ReactNode;
  className?: string;
  tone?: "default" | "muted" | "accent" | "dark";
}) {
  const toneClass =
    tone === "muted"
      ? "bg-slate-50 border-slate-200"
      : tone === "accent"
        ? "bg-cyan-50/60 border-cyan-200"
        : tone === "dark"
          ? "bg-gradient-to-br from-slate-900 via-slate-800 to-cyan-950 border-slate-700 text-white"
          : "bg-white border-slate-200";

  return (
    <div
      className={cx(
        "rounded-3xl border p-5 shadow-[0_16px_36px_rgba(15,23,42,0.08)]",
        toneClass,
        className,
      )}
    >
      {children}
    </div>
  );
}

export function SectionHeader({
  title,
  subtitle,
  eyebrow,
  className,
  titleTestId,
}: {
  title: string;
  subtitle?: string;
  eyebrow?: string;
  className?: string;
  titleTestId?: string;
}) {
  return (
    <div className={cx("space-y-3", className)}>
      {eyebrow ? (
        <p className="inline-flex rounded-full border border-cyan-200 bg-cyan-50 px-3 py-1 text-xs font-semibold uppercase tracking-wider text-cyan-900">
          {eyebrow}
        </p>
      ) : null}
      <h1 className="text-3xl font-semibold leading-tight text-slate-900 md:text-4xl" data-testid={titleTestId}>
        {title}
      </h1>
      {subtitle ? <p className="max-w-3xl text-base leading-relaxed text-slate-700 md:text-lg">{subtitle}</p> : null}
    </div>
  );
}

export function StatusBadge({ status }: { status: string }) {
  const normalized = status.toLowerCase();
  const toneClass =
    normalized.includes("confirm") || normalized.includes("accept") || normalized.includes("sent")
      ? "border-emerald-200 bg-emerald-50 text-emerald-800"
      : normalized.includes("cancel") || normalized.includes("failed") || normalized.includes("error")
        ? "border-rose-200 bg-rose-50 text-rose-800"
        : normalized.includes("open") || normalized.includes("pending") || normalized.includes("unconfirm")
          ? "border-amber-200 bg-amber-50 text-amber-800"
          : "border-slate-200 bg-slate-100 text-slate-700";

  return (
    <span className={cx("inline-flex rounded-full border px-2.5 py-1 text-xs font-semibold uppercase tracking-wide", toneClass)}>
      {status}
    </span>
  );
}

type InputProps = InputHTMLAttributes<HTMLInputElement> & { label?: string };

export const Input = forwardRef<HTMLInputElement, InputProps>(function Input(
  { className, ...props },
  ref,
) {
  return (
    <input
      ref={ref}
      className={cx(
        "h-11 w-full rounded-xl border border-slate-300 bg-white px-3 text-sm text-slate-900 shadow-sm transition placeholder:text-slate-400 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-cyan-500 focus-visible:ring-offset-1",
        className,
      )}
      {...props}
    />
  );
});

type SelectProps = SelectHTMLAttributes<HTMLSelectElement>;

export const Select = forwardRef<HTMLSelectElement, SelectProps>(function Select(
  { className, children, ...props },
  ref,
) {
  return (
    <select
      ref={ref}
      className={cx(
        "h-11 w-full rounded-xl border border-slate-300 bg-white px-3 text-sm text-slate-900 shadow-sm transition focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-cyan-500 focus-visible:ring-offset-1",
        className,
      )}
      {...props}
    >
      {children}
    </select>
  );
});

type TextareaProps = TextareaHTMLAttributes<HTMLTextAreaElement>;

export const Textarea = forwardRef<HTMLTextAreaElement, TextareaProps>(function Textarea(
  { className, ...props },
  ref,
) {
  return (
    <textarea
      ref={ref}
      className={cx(
        "min-h-28 w-full rounded-xl border border-slate-300 bg-white px-3 py-2.5 text-sm text-slate-900 shadow-sm transition placeholder:text-slate-400 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-cyan-500 focus-visible:ring-offset-1",
        className,
      )}
      {...props}
    />
  );
});

export function EmptyState({
  title,
  description,
  className,
}: {
  title: string;
  description: string;
  className?: string;
}) {
  return (
    <div className={cx("rounded-2xl border border-dashed border-slate-300 bg-slate-50 px-4 py-6 text-center", className)}>
      <p className="text-sm font-semibold text-slate-800">{title}</p>
      <p className="mt-1 text-sm text-slate-600">{description}</p>
    </div>
  );
}

export function TableShell({
  children,
  className,
}: {
  children: ReactNode;
  className?: string;
}) {
  return (
    <div className={cx("overflow-x-auto rounded-2xl border border-slate-200 bg-white", className)}>
      <table className="w-full border-collapse text-sm">{children}</table>
    </div>
  );
}

export function PageContainer({
  children,
  className,
  width = "wide",
}: {
  children: ReactNode;
  className?: string;
  width?: "wide" | "narrow";
}) {
  return (
    <main
      className={cx(
        "mx-auto w-full px-6 pb-24 pt-14",
        width === "wide" ? "max-w-6xl" : "max-w-4xl",
        className,
      )}
    >
      {children}
    </main>
  );
}

export function FeedbackMessage({
  tone,
  children,
}: {
  tone: "loading" | "error" | "success" | "info";
  children: ReactNode;
}) {
  const toneClass =
    tone === "loading"
      ? "border-slate-200 bg-slate-50 text-slate-700"
      : tone === "error"
        ? "border-rose-200 bg-rose-50 text-rose-800"
        : tone === "success"
          ? "border-emerald-200 bg-emerald-50 text-emerald-800"
          : "border-cyan-200 bg-cyan-50 text-cyan-900";

  return <p className={cx("rounded-xl border px-3 py-2 text-sm", toneClass)}>{children}</p>;
}
