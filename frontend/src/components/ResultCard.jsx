/**
 * ResultCard — Displays stylometric analysis results.
 *
 * Props:
 *   result  – the analysis response object from the backend
 */
export default function ResultCard({ result }) {
  if (!result) return null

  const {
    ai_likelihood,
    burstiness,
    repetition_density,
    lexical_diversity,
    suspicion_score,
    risk_level,
  } = result

  /** Badge color mapping */
  const badgeStyles = {
    Low: 'bg-emerald-500/15 text-emerald-400 border-emerald-500/30',
    Medium: 'bg-amber-500/15 text-amber-400 border-amber-500/30',
    High: 'bg-red-500/15 text-red-400 border-red-500/30',
  }

  /** Progress bar gradient for suspicion gauge */
  const gaugeColor =
    risk_level === 'Low'
      ? 'from-emerald-500 to-emerald-400'
      : risk_level === 'Medium'
        ? 'from-amber-500 to-yellow-400'
        : 'from-red-500 to-rose-400'

  /** Individual stat card */
  const Stat = ({ label, value, suffix = '', icon }) => (
    <div className="rounded-xl bg-astra-bg/60 border border-astra-border p-4 flex flex-col gap-1 hover:border-astra-accent/40 transition-colors">
      <span className="text-xs font-medium text-astra-text-muted uppercase tracking-wide flex items-center gap-1.5">
        <span>{icon}</span>
        {label}
      </span>
      <span className="text-2xl font-bold text-astra-text">
        {typeof value === 'number' ? value.toFixed(4) : value}
        <span className="text-sm font-normal text-astra-text-muted">{suffix}</span>
      </span>
    </div>
  )

  return (
    <div className="animate-fade-in-up" style={{ animationDelay: '0.15s' }}>
      <div className="relative rounded-2xl border border-astra-border bg-astra-card/60 backdrop-blur-xl p-6 shadow-lg">
        {/* Glow border */}
        <div className="absolute -inset-px rounded-2xl bg-gradient-to-r from-astra-cyan/20 via-transparent to-astra-accent/20 pointer-events-none" />

        <div className="relative z-10">
          {/* Header row */}
          <div className="flex items-center justify-between mb-6">
            <h2 className="text-lg font-bold text-astra-text tracking-tight">
              📊 Analysis Results
            </h2>
            <span
              className={`px-3 py-1 text-xs font-semibold rounded-full border ${badgeStyles[risk_level]}`}
            >
              {risk_level} Risk
            </span>
          </div>

          {/* Suspicion gauge */}
          <div className="mb-6">
            <div className="flex items-end justify-between mb-2">
              <span className="text-sm font-medium text-astra-text-muted">
                Suspicion Score
              </span>
              <span className="text-3xl font-extrabold text-astra-text">
                {(suspicion_score * 100).toFixed(1)}
                <span className="text-base font-normal text-astra-text-muted">%</span>
              </span>
            </div>
            <div className="w-full h-3 rounded-full bg-astra-bg/80 overflow-hidden">
              <div
                className={`h-full rounded-full bg-gradient-to-r ${gaugeColor} transition-all duration-700 ease-out`}
                style={{ width: `${Math.min(suspicion_score * 100, 100)}%` }}
              />
            </div>
          </div>

          {/* Stats grid */}
          <div className="grid grid-cols-2 gap-3">
            <Stat
              icon="🤖"
              label="AI Likelihood"
              value={ai_likelihood}
            />
            <Stat
              icon="📈"
              label="Burstiness"
              value={burstiness}
            />
            <Stat
              icon="🔁"
              label="Repetition Density"
              value={repetition_density}
            />
            <Stat
              icon="📚"
              label="Lexical Diversity"
              value={lexical_diversity}
            />
          </div>
        </div>
      </div>
    </div>
  )
}
