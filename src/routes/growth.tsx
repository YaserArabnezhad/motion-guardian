import { createFileRoute } from "@tanstack/react-router";
import { TrendingUp } from "lucide-react";
import bodyImg from "@/assets/body-wireframe.png";

export const Route = createFileRoute("/growth")({
  head: () => ({
    meta: [
      { title: "روند رشد — حرکت‌بان" },
      { name: "description", content: "نمایش بصری بهبود سلامت حرکت در طول زمان." },
    ],
  }),
  component: Growth,
});

const periods = ["امروز", "هفته", "ماه", "سال"];
const bars = [40, 52, 48, 60, 58, 72, 78, 70, 82, 88, 86, 94];

function Growth() {
  return (
    <div className="mx-auto max-w-6xl px-5 pt-6 md:px-8 md:pt-10">
      <div className="mb-8 flex flex-wrap items-end justify-between gap-4">
        <div>
          <p className="text-xs text-muted-foreground">پرتره سلامت حرکتی</p>
          <h1 className="mt-1 text-3xl font-extrabold md:text-4xl">روند رشد شما</h1>
        </div>
        <div className="flex gap-1 rounded-full border border-hairline bg-surface p-1">
          {periods.map((p, i) => (
            <button key={p} className={[
              "rounded-full px-4 py-1.5 text-xs font-bold transition-colors",
              i === 2 ? "bg-primary text-primary-foreground" : "text-muted-foreground",
            ].join(" ")}>{p}</button>
          ))}
        </div>
      </div>

      <div className="grid gap-6 lg:grid-cols-[1fr_1.2fr]">
        {/* Body comparison */}
        <section className="relative rounded-[2.5rem] border border-hairline bg-surface p-6 md:p-10">
          <div className="absolute -inset-10 rounded-full bg-primary/10 blur-3xl" aria-hidden />
          <h2 className="relative mb-2 text-lg font-bold">نقشه بهبود بدن</h2>
          <p className="relative mb-4 text-xs text-muted-foreground">مقایسه ماه گذشته با امروز</p>

          <div className="relative grid grid-cols-2 gap-4">
            <BodySide label="ماه گذشته" img={bodyImg} dim />
            <BodySide label="امروز" img={bodyImg} highlights />
          </div>

          <div className="relative mt-6 grid grid-cols-3 gap-2">
            <Legend tone="safe" label="بهبود یافته" />
            <Legend tone="caution" label="بدون تغییر" />
            <Legend tone="danger" label="نیاز به توجه" />
          </div>
        </section>

        {/* Trend column */}
        <section className="space-y-5">
          {/* Headline change */}
          <div className="rounded-[2rem] border border-safe/30 bg-safe/10 p-6 ring-1 ring-safe/20">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-xs text-muted-foreground">رشد ایمنی کلی</p>
                <p className="mt-1 text-4xl font-extrabold text-safe">+۱۸٪</p>
                <p className="text-xs text-foreground/80">نسبت به ماه گذشته</p>
              </div>
              <div className="grid size-14 place-items-center rounded-full bg-safe/20 text-safe glow-safe">
                <TrendingUp className="size-7" />
              </div>
            </div>

            {/* Wave bars */}
            <div className="mt-6 flex h-24 items-end gap-1.5">
              {bars.map((h, i) => (
                <div
                  key={i}
                  className="flex-1 rounded-t-md"
                  style={{
                    height: `${h}%`,
                    background: i === bars.length - 1
                      ? "oklch(0.78 0.18 150)"
                      : `oklch(0.78 0.18 150 / ${0.15 + (i / bars.length) * 0.5})`,
                  }}
                />
              ))}
            </div>
            <div className="mt-2 flex justify-between text-[10px] text-muted-foreground">
              <span>هفته ۱</span>
              <span>هفته ۱۲</span>
            </div>
          </div>

          {/* Region rings */}
          <div className="grid grid-cols-2 gap-4">
            <RegionRing label="شانه" value={86} tone="safe" />
            <RegionRing label="آرنج" value={64} tone="caution" />
            <RegionRing label="کمر" value={48} tone="danger" />
            <RegionRing label="زانو" value={92} tone="safe" />
          </div>
        </section>
      </div>
    </div>
  );
}

function BodySide({ label, img, dim, highlights }: { label: string; img: string; dim?: boolean; highlights?: boolean }) {
  return (
    <div className="relative aspect-[1/2] overflow-hidden rounded-2xl bg-surface-2 p-3">
      <p className="absolute right-3 top-3 z-10 rounded-full bg-background/60 px-2 py-0.5 text-[10px] backdrop-blur">{label}</p>
      <img
        src={img}
        alt={`بدن ${label}`}
        className={`absolute inset-0 m-auto h-full w-auto object-contain mix-blend-screen ${dim ? "opacity-30 grayscale" : "opacity-90"}`}
        loading="lazy"
      />
      {highlights && (
        <>
          <span className="absolute top-[24%] right-[28%] size-3 rounded-full bg-safe glow-safe" />
          <span className="absolute top-[42%] left-[24%] size-3 rounded-full bg-caution" />
          <span className="absolute bottom-[26%] right-[24%] size-3 rounded-full bg-safe glow-safe" />
        </>
      )}
    </div>
  );
}

function Legend({ tone, label }: { tone: "safe" | "caution" | "danger"; label: string }) {
  const color = tone === "safe" ? "bg-safe" : tone === "caution" ? "bg-caution" : "bg-danger";
  return (
    <div className="flex items-center gap-2 text-[11px] text-muted-foreground">
      <span className={`size-2 rounded-full ${color}`} />
      {label}
    </div>
  );
}

function RegionRing({ label, value, tone }: { label: string; value: number; tone: "safe" | "caution" | "danger" }) {
  const color = tone === "safe" ? "oklch(0.78 0.18 150)" : tone === "caution" ? "oklch(0.82 0.16 85)" : "oklch(0.66 0.22 25)";
  const circ = 2 * Math.PI * 32;
  const dash = (value / 100) * circ;
  return (
    <div className="rounded-2xl border border-hairline bg-surface p-5">
      <div className="flex items-center gap-4">
        <svg width="80" height="80" viewBox="0 0 80 80" className="-rotate-90">
          <circle cx="40" cy="40" r="32" stroke="oklch(1 0 0 / 0.08)" strokeWidth="6" fill="none" />
          <circle cx="40" cy="40" r="32" stroke={color} strokeWidth="6" fill="none"
            strokeDasharray={`${dash} ${circ}`} strokeLinecap="round" />
        </svg>
        <div>
          <p className="text-xs text-muted-foreground">{label}</p>
          <p className="text-2xl font-extrabold" style={{ color }}>{value}</p>
        </div>
      </div>
    </div>
  );
}
