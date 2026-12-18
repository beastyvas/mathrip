import { motion } from "framer-motion";

export type Tab = "home" | "learn" | "review" | "profile";
export const TABS: Tab[] = ["home", "learn", "review", "profile"];

const LABELS: Record<Tab, string> = { home: "Home", learn: "Learn", review: "Review", profile: "Profile" };

const ICONS: Record<Tab, React.ReactNode> = {
  home: <path d="M4 11l8-6.5 8 6.5V20h-5.5v-5.5h-5V20H4z" />,
  learn: (
    <>
      <circle cx="6" cy="18" r="2.2" />
      <circle cx="12" cy="12" r="2.2" />
      <circle cx="18" cy="6" r="2.2" />
      <path d="M6 18L18 6" strokeDasharray="0.5 3.5" />
    </>
  ),
  review: <path d="M19.5 12a7.5 7.5 0 1 1-2.2-5.3M19.5 4.5v4.2h-4.2" />,
  profile: (
    <>
      <circle cx="12" cy="8.5" r="3.8" />
      <path d="M4.5 20c1.2-3.6 4-5.3 7.5-5.3s6.3 1.7 7.5 5.3" />
    </>
  ),
};

export function TabBar({ tab, onChange }: { tab: Tab; onChange: (t: Tab) => void }) {
  return (
    <nav className="safe-bottom border-t border-grid bg-paper/92 backdrop-blur" aria-label="Main">
      <ul className="mx-auto flex max-w-xl">
        {TABS.map((t) => {
          const on = t === tab;
          return (
            <li key={t} className="flex-1">
              <button
                type="button"
                data-testid={`tab-${t}`}
                aria-current={on ? "page" : undefined}
                onClick={() => onChange(t)}
                className={`relative flex min-h-[56px] w-full flex-col items-center justify-center gap-0.5 text-[11px] font-medium ${on ? "text-accent" : "text-ink-soft"}`}
              >
                {on && <motion.span layoutId="tab-dot" className="absolute top-1 h-1 w-6 rounded-full bg-accent" />}
                <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.9" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
                  {ICONS[t]}
                </svg>
                {LABELS[t]}
              </button>
            </li>
          );
        })}
      </ul>
    </nav>
  );
}
