import { Link, useRouterState } from "@tanstack/react-router";
import { Home, Activity, Users, TrendingUp, User } from "lucide-react";
import type { ReactNode } from "react";

const navItems = [
  { to: "/", label: "خانه", icon: Home },
  { to: "/live", label: "تحلیل زنده", icon: Activity },
  { to: "/hall", label: "حالت سالن", icon: Users },
  { to: "/growth", label: "روند رشد", icon: TrendingUp },
  { to: "/profile", label: "پروفایل", icon: User },
] as const;

export function AppShell({ children }: { children: ReactNode }) {
  const pathname = useRouterState({ select: (s) => s.location.pathname });

  return (
    <div className="min-h-dvh bg-background text-foreground">
      {/* Top bar — desktop */}
      <header className="sticky top-0 z-40 hidden border-b border-hairline bg-background/70 backdrop-blur-xl md:block">
        <div className="mx-auto flex h-16 max-w-7xl items-center justify-between px-8">
          <Link to="/" className="flex items-center gap-3">
            <span className="relative grid size-9 place-items-center rounded-xl bg-primary/15 ring-1 ring-primary/40">
              <span className="size-2.5 rounded-full bg-primary animate-breathe" />
              <span className="absolute inset-0 rounded-xl bg-primary/20 animate-pulse-ring" />
            </span>
            <span className="text-lg font-extrabold tracking-tight">حرکت‌بان</span>
          </Link>

          <nav className="flex items-center gap-1">
            {navItems.map(({ to, label }) => {
              const active = pathname === to || (to !== "/" && pathname.startsWith(to));
              return (
                <Link
                  key={to}
                  to={to}
                  className={[
                    "rounded-full px-4 py-2 text-sm font-medium transition-colors",
                    active
                      ? "bg-primary/15 text-primary"
                      : "text-muted-foreground hover:text-foreground",
                  ].join(" ")}
                >
                  {label}
                </Link>
              );
            })}
          </nav>

          <Link
            to="/live"
            className="rounded-full bg-primary px-5 py-2 text-sm font-bold text-primary-foreground glow-primary hover:scale-[0.98] transition-transform"
          >
            شروع تحلیل
          </Link>
        </div>
      </header>

      {/* Mobile top brand bar */}
      <header className="sticky top-0 z-40 flex h-14 items-center justify-between border-b border-hairline bg-background/80 px-5 backdrop-blur-xl md:hidden">
        <Link to="/" className="flex items-center gap-2">
          <span className="grid size-7 place-items-center rounded-lg bg-primary/15 ring-1 ring-primary/40">
            <span className="size-2 rounded-full bg-primary animate-breathe" />
          </span>
          <span className="font-extrabold">حرکت‌بان</span>
        </Link>
        <span className="text-xs text-muted-foreground">سنگ‌نوردی</span>
      </header>

      <main className="pb-28 md:pb-12">{children}</main>

      {/* Floating bottom nav — mobile */}
      <nav className="fixed bottom-4 left-1/2 z-50 w-[min(92vw,420px)] -translate-x-1/2 md:hidden">
        <div className="glass flex items-center justify-around rounded-full p-1.5">
          {navItems.map(({ to, label, icon: Icon }) => {
            const active = pathname === to || (to !== "/" && pathname.startsWith(to));
            return (
              <Link
                key={to}
                to={to}
                aria-label={label}
                className={[
                  "flex h-11 w-11 items-center justify-center rounded-full transition-all",
                  active
                    ? "bg-primary text-primary-foreground glow-primary scale-110"
                    : "text-muted-foreground",
                ].join(" ")}
              >
                <Icon className="size-5" strokeWidth={2} />
              </Link>
            );
          })}
        </div>
      </nav>
    </div>
  );
}
