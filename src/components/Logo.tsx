/** Original geometric mark: a plotted line rising through three grid points. */
export function Logo({ size = 28 }: { size?: number }) {
  return (
    <svg width={size} height={size} viewBox="0 0 64 64" aria-hidden="true">
      <rect x="2" y="2" width="60" height="60" rx="14" fill="var(--color-accent)" />
      <path d="M14 46 L32 30 L50 18" stroke="var(--color-accent-ink)" strokeWidth="5" strokeLinecap="round" fill="none" />
      <circle cx="14" cy="46" r="5" fill="var(--color-accent-ink)" />
      <circle cx="32" cy="30" r="5" fill="var(--color-accent-ink)" />
      <circle cx="50" cy="18" r="5" fill="var(--color-accent-ink)" />
    </svg>
  );
}
