import { createFileRoute, Link } from "@tanstack/react-router";
import { Activity, Users, TrendingUp, ChevronLeft, Mountain } from "lucide-react";
import bodyImg from "@/assets/body-wireframe.png";

export const Route = createFileRoute("/")({
  head: () => ({
    meta: [
      { title: "حرکت‌بان — نگهبان هوشمند سلامت حرکت" },
      { name: "description", content: "تحلیل زنده حرکات بدن با هوش مصنوعی برای پیشگیری از آسیب‌های ورزشی." },
    ],
  }),
  component: Home,
});

function Home() {
  return (
    <div className="mx-auto max-w-6xl px-5 pt-6 md:px-8 md:pt-16">
      {/* Hero */}
      <section className="grid items-center gap-10 lg:grid-cols-[1.1fr_1fr]">
        <div className="space-y-7">
          <div className="inline-flex items-center gap-2 rounded-full border border-hairline bg-surface px-3 py-1 text-xs text-muted-foreground">
            <span className="size-1.5 rounded-full bg-safe animate-breathe" />
            وضعیت سامانه: پایدار
          </div>

          <h1 className="text-4xl font-extrabold leading-[1.15] tracking-tight md:text-6xl">
            نگهبان هوشمندِ <br />
            <span className="text-primary">حرکت شما</span> روی دیواره
          </h1>
          <p className="max-w-lg text-base text-muted-foreground md:text-lg">
            با دوربین موبایل یا سالن، حرکات شما لحظه‌به‌لحظه تحلیل می‌شود تا قبل از وقوع آسیب،
            هشدار بگیرید و سالم رشد کنید.
          </p>

          <div className="flex flex-wrap gap-3 pt-2">
            <Link
              to="/live"
              className="group inline-flex items-center gap-2 rounded-2xl bg-primary px-6 py-4 text-base font-bold text-primary-foreground glow-primary"
            >
              <Activity className="size-5" />
              شروع تحلیل زنده
              <ChevronLeft className="size-4 transition-transform group-hover:-translate-x-1" />
            </Link>
            <Link
              to="/hall"
              className="inline-flex items-center gap-2 rounded-2xl border border-hairline bg-surface px-6 py-4 text-base font-bold"
            >
              <Users className="size-5" />
              حالت سالن
            </Link>
          </div>

          <div className="flex items-center gap-6 pt-4 text-xs text-muted-foreground">
            <SportPill active label="سنگ‌نوردی" />
            <SportPill label="یوگا" soon />
            <SportPill label="وزنه" soon />
          </div>
        </div>

        {/* Hero body card */}
        <div className="relative">
          <div className="absolute -inset-10 rounded-full bg-primary/10 blur-3xl" aria-hidden />
          <div className="relative aspect-[4/5] overflow-hidden rounded-[2.5rem] border border-hairline bg-surface p-6">
            <div className="absolute inset-0 bg-[radial-gradient(circle_at_50%_30%,oklch(0.82_0.16_185_/_0.18),transparent_60%)]" />
            <div className="relative grid h-full place-items-center">
              <img
                src={bodyImg}
                alt="نقشه آناتومیک بدن"
                className="h-full w-auto object-contain mix-blend-screen opacity-90 animate-drift"
              />
              {/* Floating joint badges */}
              <Badge className="top-[22%] right-[14%]" tone="safe" label="کتف · ایمن" />
              <Badge className="top-[44%] left-[12%]" tone="caution" label="آرنج · مراقبت" />
              <Badge className="bottom-[22%] right-[10%]" tone="danger" label="زانو · ریسک" />
            </div>
          </div>
        </div>
      </section>

      {/* Quick actions */}
      <section className="mt-14 grid gap-4 md:grid-cols-3">
        <ActionCard to="/live" tone="primary" icon={Activity} title="تحلیل زنده" desc="دوربین موبایل، پایش لحظه‌ای" />
        <ActionCard to="/hall" tone="default" icon={Users} title="مانیتورینگ سالن" desc="چند ورزشکار همزمان" />
        <ActionCard to="/growth" tone="default" icon={TrendingUp} title="روند رشد" desc="بهبود سلامت حرکت" />
      </section>

      {/* Today summary */}
      <section className="mt-10 rounded-[2rem] border border-hairline bg-surface p-6 md:p-10">
        <div className="flex flex-wrap items-end justify-between gap-4">
          <div>
            <p className="text-xs text-muted-foreground">امروز، ۲۴ اردیبهشت</p>
            <h2 className="mt-1 text-2xl font-bold md:text-3xl">سلامت حرکت شما عالی است</h2>
          </div>
          <div className="flex items-center gap-2 rounded-full bg-safe/15 px-3 py-1.5 text-sm font-bold text-safe">
            <span className="size-1.5 rounded-full bg-safe animate-breathe" />
            ۹۴٪ ایمن
          </div>
        </div>

        <div className="mt-8 grid gap-4 md:grid-cols-4">
          <Stat label="جلسات ماه" value="۱۲" />
          <Stat label="دقایق پایش" value="۳۲۰" />
          <Stat label="هشدارها" value="۳" tone="caution" />
          <Stat label="رشد ماهانه" value="+۱۸٪" tone="safe" />
        </div>
      </section>
    </div>
  );
}

function SportPill({ label, active, soon }: { label: string; active?: boolean; soon?: boolean }) {
  return (
    <span className={[
      "inline-flex items-center gap-2 rounded-full px-3 py-1 text-xs",
      active ? "bg-primary/15 text-primary ring-1 ring-primary/30" : "bg-surface text-muted-foreground",
    ].join(" ")}>
      <Mountain className="size-3" />
      {label}
      {soon && <span className="text-[10px] opacity-70">به‌زودی</span>}
    </span>
  );
}

function Badge({ className, tone, label }: { className?: string; tone: "safe" | "caution" | "danger"; label: string }) {
  const toneMap = {
    safe: "bg-safe/15 text-safe ring-safe/30",
    caution: "bg-caution/15 text-caution ring-caution/30",
    danger: "bg-danger/15 text-danger ring-danger/40",
  } as const;
  return (
    <span className={`absolute ${className} glass rounded-xl px-3 py-1.5 text-[11px] font-bold ring-1 ${toneMap[tone]}`}>
      {label}
    </span>
  );
}

function ActionCard({
  to, icon: Icon, title, desc, tone,
}: { to: string; icon: any; title: string; desc: string; tone: "primary" | "default" }) {
  const isPrimary = tone === "primary";
  return (
    <Link
      to={to}
      className={[
        "group relative overflow-hidden rounded-2xl border p-6 transition-transform hover:scale-[0.99]",
        isPrimary
          ? "border-primary/30 bg-primary/10"
          : "border-hairline bg-surface",
      ].join(" ")}
    >
      <div className={[
        "mb-10 grid size-12 place-items-center rounded-xl",
        isPrimary ? "bg-primary text-primary-foreground glow-primary" : "bg-surface-2 text-foreground",
      ].join(" ")}>
        <Icon className="size-6" />
      </div>
      <h3 className="text-lg font-bold">{title}</h3>
      <p className="mt-1 text-sm text-muted-foreground">{desc}</p>
      <ChevronLeft className="absolute bottom-6 left-6 size-4 text-muted-foreground transition-transform group-hover:-translate-x-1" />
    </Link>
  );
}

function Stat({ label, value, tone }: { label: string; value: string; tone?: "safe" | "caution" }) {
  const toneColor = tone === "safe" ? "text-safe" : tone === "caution" ? "text-caution" : "text-foreground";
  return (
    <div className="rounded-xl border border-hairline bg-surface-2 p-4">
      <p className="text-xs text-muted-foreground">{label}</p>
      <p className={`mt-1 text-2xl font-extrabold ${toneColor}`}>{value}</p>
    </div>
  );
}
