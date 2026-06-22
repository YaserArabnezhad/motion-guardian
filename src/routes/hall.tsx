import { createFileRoute } from "@tanstack/react-router";
import c1 from "@/assets/climber-1.jpg";
import c2 from "@/assets/climber-2.jpg";
import c3 from "@/assets/climber-3.jpg";
import { AlertTriangle } from "lucide-react";

export const Route = createFileRoute("/hall")({
  head: () => ({
    meta: [
      { title: "حالت سالن — حرکت‌بان" },
      { name: "description", content: "پایش همزمان چند ورزشکار در سالن با تشخیص فردی و هشدار زنده." },
    ],
  }),
  component: HallView,
});

const athletes = [
  { name: "رضا علوی", route: "دیواره عمودی · مسیر B12", img: c1, status: "safe" as const, score: 92 },
  { name: "سارا مهدوی", route: "اورهنگ · مسیر A3", img: c2, status: "danger" as const, score: 41, alert: "فشار شدید روی شانه چپ" },
  { name: "امیر نوری", route: "بولدرینگ · بخش ۳", img: c3, status: "caution" as const, score: 67 },
  { name: "نگار رضوی", route: "اورهنگ · مسیر A1", img: c1, status: "safe" as const, score: 88 },
  { name: "بهنام کاوه", route: "دیواره عمودی · B7", img: c3, status: "safe" as const, score: 95 },
  { name: "مهسا قاسمی", route: "بولدرینگ · بخش ۱", img: c2, status: "caution" as const, score: 72 },
];

function HallView() {
  return (
    <div className="mx-auto max-w-7xl px-4 pt-6 md:px-8 md:pt-10">
      <div className="mb-8 flex flex-wrap items-end justify-between gap-4">
        <div>
          <p className="text-xs text-muted-foreground">دوربین شمال · دیواره غربی</p>
          <h1 className="mt-1 text-3xl font-extrabold md:text-4xl">مانیتورینگ سالن</h1>
        </div>
        <div className="flex items-center gap-3">
          <Stat label="فعال" value="۶" />
          <Stat label="در خطر" value="۱" tone="danger" />
          <Stat label="میانگین ایمنی" value="۷۵٪" tone="safe" />
        </div>
      </div>

      <div className="mb-6 flex items-center gap-3 rounded-2xl border border-danger/40 bg-danger/10 p-4 ring-1 ring-danger/30">
        <div className="grid size-10 place-items-center rounded-full bg-danger text-white">
          <AlertTriangle className="size-5" />
        </div>
        <div className="flex-1">
          <p className="text-sm font-bold text-danger">هشدار فعال · سارا مهدوی</p>
          <p className="text-xs text-muted-foreground">فشار شدید روی شانه چپ در مسیر A3</p>
        </div>
        <button className="rounded-full bg-danger px-4 py-2 text-xs font-bold text-white glow-danger">مشاهده زنده</button>
      </div>

      <div className="grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
        {athletes.map((a, i) => <AthleteCard key={i} {...a} />)}
      </div>
    </div>
  );
}

function AthleteCard({
  name, route, img, status, score, alert,
}: { name: string; route: string; img: string; status: "safe" | "caution" | "danger"; score: number; alert?: string }) {
  const ring = status === "danger" ? "ring-2 ring-danger/60 glow-danger" : status === "caution" ? "ring-1 ring-caution/40" : "ring-1 ring-hairline";
  const badgeClass = status === "danger"
    ? "bg-danger text-white animate-breathe"
    : status === "caution"
    ? "bg-caution/20 text-caution ring-1 ring-caution/40"
    : "bg-safe/15 text-safe ring-1 ring-safe/30";
  const labelText = status === "danger" ? "ریسک بالا" : status === "caution" ? "مراقبت" : "ایمن";
  const meterColor = status === "danger" ? "bg-danger" : status === "caution" ? "bg-caution" : "bg-safe";
  const haloStroke = status === "danger" ? "oklch(0.66 0.22 25)" : "oklch(0.82 0.16 185)";

  return (
    <article className={`relative aspect-[4/5] overflow-hidden rounded-3xl bg-surface ${ring}`}>
      <img src={img} alt={name} className="absolute inset-0 size-full object-cover opacity-70" loading="lazy" />
      <div className="absolute inset-0 bg-gradient-to-t from-black/95 via-black/30 to-transparent" />

      <svg className="absolute inset-0 size-full opacity-60" viewBox="0 0 200 250" aria-hidden>
        <ellipse cx="100" cy="100" rx="50" ry="60" fill="none" stroke={haloStroke} strokeWidth="1" strokeDasharray="4 4" />
      </svg>

      <div className="absolute right-4 top-4">
        <span className={`rounded-full px-3 py-1 text-[10px] font-bold ${badgeClass}`}>{labelText}</span>
      </div>

      <div className="absolute inset-x-4 bottom-4 space-y-3">
        <div>
          <p className="text-base font-extrabold">{name}</p>
          <p className="text-[11px] text-muted-foreground">{route}</p>
        </div>
        <div className="h-1.5 w-full overflow-hidden rounded-full bg-white/10">
          <div className={`h-full ${meterColor}`} style={{ width: `${score}%` }} />
        </div>
        {alert && (
          <p className="rounded-lg bg-danger/20 px-2 py-1 text-[11px] font-bold text-danger ring-1 ring-danger/30">
            {alert}
          </p>
        )}
      </div>
    </article>
  );
}

function Stat({ label, value, tone }: { label: string; value: string; tone?: "safe" | "danger" }) {
  const color = tone === "safe" ? "text-safe" : tone === "danger" ? "text-danger" : "text-foreground";
  return (
    <div className="rounded-xl border border-hairline bg-surface px-4 py-2.5">
      <p className="text-[10px] text-muted-foreground">{label}</p>
      <p className={`text-lg font-extrabold ${color}`}>{value}</p>
    </div>
  );
}
