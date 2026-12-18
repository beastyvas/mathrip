import { motion } from "framer-motion";
import type { ReactNode } from "react";

type Variant = "primary" | "good" | "miss" | "quiet";

const styles: Record<Variant, string> = {
  primary: "bg-accent text-accent-ink",
  good: "bg-good text-white dark:text-paper",
  miss: "bg-miss text-white dark:text-paper",
  quiet: "bg-sheet text-ink ring-1 ring-grid",
};

export function Button({
  children,
  onClick,
  variant = "primary",
  disabled,
  className = "",
  testId,
}: {
  children: ReactNode;
  onClick?: () => void;
  variant?: Variant;
  disabled?: boolean;
  className?: string;
  testId?: string;
}) {
  return (
    <motion.button
      type="button"
      data-testid={testId}
      whileTap={disabled ? undefined : { scale: 0.97 }}
      onClick={onClick}
      disabled={disabled}
      className={`min-h-[52px] w-full rounded-2xl px-5 font-round text-[17px] font-semibold transition-opacity focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent disabled:opacity-35 ${styles[variant]} ${className}`}
    >
      {children}
    </motion.button>
  );
}
