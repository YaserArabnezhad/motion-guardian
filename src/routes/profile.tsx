import { createFileRoute, Link } from "@tanstack/react-router";
import bodyImg from "@/assets/body-wireframe.png";

export const Route = createFileRoute("/profile")({
  head: () => ({
    meta: [
      { title: "پروفایل — حرکت‌بان" },
      { name: "description", content: "پرتره سلامت حرکتی ورزشکار." },
    ],
  }),
  component: Profile,
});

const sessions = [
  { date: "۲۴ اردیبهشت", route: "مسیر B12", score: 94, tone: "safe" as const },
  { date: "۲۱ اردیبهشت", route: "اورهنگ A3", score: 71, tone: "caution" as const },
  { date: "۱۸ اردیبهشت", route: "بولدر بخش ۲", score: 88, tone: "safe" as const },
  { date: "۱۵ اردیبهشت", route: "مسیر B9", score: 52, tone: "danger" as const },
];

function Profile() {
  return (
    <div className="mx-auto max-w-5xl px-5 pt-6 md:px-8 md:pt-10">
      {/* Identity card */}
      <section className="relative overflow-hidden rounded-[2.5rem] border border-hairline bg-surface p-6 md:p-10">
        <div className="absolute -left-20 -top-20 size-72 rounded-full bg-primary/15 blur-3xl" aria-hidden />
        <div className="relative grid items-center gap-8 md:grid-cols-[1fr_auto]">
          <div className="space-y-4">
            <p className="text-xs text-muted-foreground">پرتره سلامت حرکتی</p>
            <h1 className="text-3xl font-extrabold md:text-4xl">آرش راد</h1>
            <p className="text-sm text-muted-foreground">سنگ‌نوردی · ۲ سال تجربه</p>
            <div className="flex flex-wrap gap-2 pt-2">
              <Tag>دیواره عمودی</Tag>
              <Tag>اورهنگ</Tag>
              <Tag tone="caution">مراقبت از آرنج</Tag>
            </div>
          </div>
          <div className="relative grid size-40 place-items-center md:size-48">
            <svg viewBox="0 0 100 100" className="-rotate-90 size-full">
              <circle cx="50" cy="50" r="42" stroke="oklch(1 0 0 / 0.08)" strokeWidth="6" fill="none" />
              <circle cx="50" cy="50" r="42" stroke="oklch(0.82 0.16 185)" strokeWidth="6" fill="none"
                strokeDasharray={`${(82/100) * 2 * Math.PI * 42} ${2 * Math.PI * 42}`} strokeLinecap="round" />
            </svg>
            <div className="absolute inset-0 grid place-items-center text-center">
              <div>
                <p className="text-3xl font-extrabold text-primary">۸۲</p>
                <p className="text-[10px] text-muted-foreground">امتیاز کلی</p>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* Body portrait + recent sessions */}
      <section className="mt-6 grid gap-6 lg:grid-cols-[1fr_1.2fr]">
        <div className="relative overflow-hidden rounded-[2rem] border border-hairline bg-surface p-6">
          <h2 className="mb-4 text-lg font-bold">نقشه فعلی بدن</h2>
          <div className="relative grid aspect-[3/4] place-items-center">
            <img src={bodyImg} alt="نقشه بدن" className="h-full w-auto object-contain mix-blend-screen opacity-90" />
            <span className="absolute top-[18%] right-[22%] size-3 rounded-full bg-safe glow-safe" />
            <span className="absolute top-[36%] left-[20%] size-3 rounded-full bg-caution animate-breathe" />
            <span className="absolute top-[58%] right-[42%] size-3 rounded-full bg-safe" />
            <span className="absolute bottom-[20%] left-[28%] size-3 rounded-full bg-danger glow-danger" />
          </div>
          <div className="mt-4 grid grid-cols-3 gap-2 text-[11px]">
            <Mini tone="safe" count={5} label="ایمن" />
            <Mini tone="caution" count={2} label="مراقبت" />
            <Mini tone="danger" count={1} label="ریسک" />
          </div>
        </div>

        <div className="space-y-4">
          <div className="flex items-center justify-between">
            <h2 className="text-lg font-bold">جلسات اخیر</h2>
            <Link to="/growth" className="text-xs font-bold text-primary">روند کامل ←</Link>
          </div>
          {sessions.map((s, i) => (
            <SessionRow key={i} {...s} />
          ))}
        </div>
      </section>
    </div>
  );
}

function Tag({ children, tone }: { children: React.ReactNode; tone?: "caution" }) {
  const c = tone === "caution" ? "bg-caution/15 text-caution ring-caution/30" : "bg-primary/15 text-primary ring-primary/30";
  return <span className={`rounded-full px-3 py-1 text-[11px] font-bold ring-1 ${c}`}>{children}</span>;
}

function Mini({ tone, count, label }: { tone: "safe" | "caution" | "danger"; count: number; label: string }) {
  const c = tone === "safe" ? "text-safe" : tone === "caution" ? "text-caution" : "text-danger";
  return (
    <div className="rounded-xl border border-hairline bg-surface-2 p-3 text-center">
      <p className={`text-xl font-extrabold ${c}`}>{count}</p>
      <p className="text-muted-foreground">{label}</p>
    </div>
  );
}

function SessionRow({ date, route, score, tone }: { date: string; route: string; score: number; tone: "safe" | "caution" | "danger" }) {
  const chip =
    tone === "safe" ? "bg-safe/15 text-safe" :
    tone === "caution" ? "bg-caution/15 text-caution" :
    "bg-danger/15 text-danger";
  const bar =
    tone === "safe" ? "bg-safe" :
    tone === "caution" ? "bg-caution" :
    "bg-danger";
  return (
    <div className="flex items-center gap-4 rounded-2xl border border-hairline bg-surface p-4">
      <div className={`grid size-12 place-items-center rounded-xl font-extrabold ${chip}`}>
        {score}
      </div>
      <div className="flex-1">
        <p className="text-sm font-bold">{route}</p>
        <p className="text-[11px] text-muted-foreground">{date}</p>
      </div>
      <div className="h-2 w-24 overflow-hidden rounded-full bg-white/5">
        <div className={`h-full ${bar}`} style={{ width: `${score}%` }} />
      </div>
    </div>
  );
}
