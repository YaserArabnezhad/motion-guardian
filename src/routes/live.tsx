import { createFileRoute, Link } from "@tanstack/react-router";
import { AlertTriangle, Pause, RotateCcw, Settings2, X } from "lucide-react";
import climberImg from "@/assets/climber-live.jpg";

export const Route = createFileRoute("/live")({
  head: () => ({
    meta: [
      { title: "تحلیل زنده — حرکت‌بان" },
      { name: "description", content: "تحلیل لحظه‌ای حرکات با تشخیص مفاصل و هشدار سلامت حرکت." },
    ],
  }),
  component: Live,
});

function Live() {
  return (
    <div className="mx-auto max-w-3xl px-4 pt-4 md:pt-10">
      <div className="mb-4 flex items-center justify-between md:mb-6">
        <div>
          <h1 className="text-xl font-extrabold md:text-3xl">تحلیل زنده مفاصل</h1>
          <p className="text-xs text-muted-foreground md:text-sm">ورزشکار: آرش راد · مسیر B12</p>
        </div>
        <Link to="/" aria-label="بستن" className="grid size-10 place-items-center rounded-full bg-surface">
          <X className="size-5" />
        </Link>
      </div>

      {/* Camera canvas */}
      <div className="relative aspect-[9/16] w-full overflow-hidden rounded-[2rem] border border-hairline bg-black md:aspect-[4/5]">
        <img src={climberImg} alt="ویدیو زنده ورزشکار" className="absolute inset-0 size-full object-cover opacity-90" />

        {/* Dim vignette */}
        <div className="absolute inset-0 bg-gradient-to-t from-black/80 via-transparent to-black/40" />

        {/* HUD top */}
        <div className="absolute inset-x-0 top-0 flex items-start justify-between p-4">
          <span className="glass inline-flex items-center gap-2 rounded-full px-3 py-1.5 text-[11px] font-bold">
            <span className="size-1.5 rounded-full bg-danger animate-breathe" />
            LIVE
          </span>
          <div className="glass rounded-2xl px-4 py-2 text-left">
            <p className="text-[10px] uppercase tracking-[0.2em] text-muted-foreground">ضریب ایمنی</p>
            <p className="text-xl font-extrabold text-caution">۶۸٪</p>
          </div>
        </div>

        {/* Skeleton overlay (SVG) */}
        <svg viewBox="0 0 400 700" className="absolute inset-0 size-full" aria-hidden>
          <defs>
            <filter id="glow" x="-50%" y="-50%" width="200%" height="200%">
              <feGaussianBlur stdDeviation="3" result="blur" />
              <feMerge><feMergeNode in="blur" /><feMergeNode in="SourceGraphic" /></feMerge>
            </filter>
          </defs>
          {/* connection lines */}
          <g stroke="oklch(0.82 0.16 185 / 0.6)" strokeWidth="1.5" filter="url(#glow)" fill="none">
            <line x1="200" y1="200" x2="170" y2="260" />
            <line x1="200" y1="200" x2="230" y2="260" />
            <line x1="170" y1="260" x2="140" y2="340" />
            <line x1="230" y1="260" x2="270" y2="340" />
            <line x1="200" y1="200" x2="200" y2="380" />
            <line x1="200" y1="380" x2="175" y2="490" />
            <line x1="200" y1="380" x2="225" y2="490" />
            <line x1="175" y1="490" x2="165" y2="600" />
            <line x1="225" y1="490" x2="235" y2="600" />
          </g>
          {/* joints — green */}
          <Joint cx={200} cy={200} tone="safe" label="گردن" />
          <Joint cx={170} cy={260} tone="safe" />
          <Joint cx={140} cy={340} tone="safe" />
          <Joint cx={200} cy={380} tone="safe" />
          <Joint cx={175} cy={490} tone="caution" label="ران" />
          <Joint cx={225} cy={490} tone="safe" />
          <Joint cx={165} cy={600} tone="safe" />
          <Joint cx={235} cy={600} tone="safe" />
          {/* danger joint */}
          <Joint cx={270} cy={340} tone="danger" pulse label="آرنج راست" />
        </svg>

        {/* Live alert */}
        <div className="absolute bottom-28 left-1/2 w-[90%] max-w-sm -translate-x-1/2 animate-drift">
          <div className="glass flex items-center gap-3 rounded-2xl border border-danger/40 bg-danger/15 p-3 ring-1 ring-danger/40">
            <div className="grid size-10 place-items-center rounded-full bg-danger text-white">
              <AlertTriangle className="size-5" strokeWidth={2.5} />
            </div>
            <div className="flex-1">
              <p className="text-sm font-bold text-danger">فشار آرنج راست</p>
              <p className="text-[11px] text-foreground/80">زاویه بدن را کمی به چپ بچرخان</p>
            </div>
          </div>
        </div>

        {/* HUD bottom */}
        <div className="absolute inset-x-0 bottom-0 flex items-center justify-center gap-3 p-4">
          <button aria-label="تنظیمات" className="glass grid size-12 place-items-center rounded-full">
            <Settings2 className="size-5" />
          </button>
          <button aria-label="توقف" className="grid size-16 place-items-center rounded-full bg-white text-background glow-primary">
            <Pause className="size-7" strokeWidth={2.5} />
          </button>
          <button aria-label="بازنشانی" className="glass grid size-12 place-items-center rounded-full">
            <RotateCcw className="size-5" />
          </button>
        </div>
      </div>

      {/* Live readouts */}
      <div className="mt-4 grid grid-cols-3 gap-3">
        <Readout label="تعادل" value="عالی" tone="safe" />
        <Readout label="فشار مفصل" value="بالا" tone="danger" />
        <Readout label="دامنه حرکت" value="مناسب" tone="safe" />
      </div>
    </div>
  );
}

function Joint({
  cx, cy, tone, pulse, label,
}: { cx: number; cy: number; tone: "safe" | "caution" | "danger"; pulse?: boolean; label?: string }) {
  const color = tone === "safe" ? "oklch(0.78 0.18 150)" : tone === "caution" ? "oklch(0.82 0.16 85)" : "oklch(0.66 0.22 25)";
  return (
    <g>
      {pulse && <circle cx={cx} cy={cy} r="18" fill={color} opacity="0.25"><animate attributeName="r" values="10;24;10" dur="1.6s" repeatCount="indefinite" /><animate attributeName="opacity" values="0.4;0;0.4" dur="1.6s" repeatCount="indefinite" /></circle>}
      <circle cx={cx} cy={cy} r="6" fill={color} stroke="white" strokeOpacity="0.4" strokeWidth="1.5" />
      {label && (
        <text x={cx + 14} y={cy + 4} fontSize="11" fontWeight="700" fill={color} fontFamily="Vazirmatn Variable">
          {label}
        </text>
      )}
    </g>
  );
}

function Readout({ label, value, tone }: { label: string; value: string; tone: "safe" | "caution" | "danger" }) {
  const toneClass = tone === "safe" ? "text-safe" : tone === "caution" ? "text-caution" : "text-danger";
  return (
    <div className="rounded-xl border border-hairline bg-surface p-3 text-center">
      <p className="text-[10px] text-muted-foreground">{label}</p>
      <p className={`mt-1 text-sm font-bold ${toneClass}`}>{value}</p>
    </div>
  );
}
