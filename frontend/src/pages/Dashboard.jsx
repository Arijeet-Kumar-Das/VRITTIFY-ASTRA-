import { useState } from 'react'
import InputForm from '../components/InputForm'
import ResultCard from '../components/ResultCard'

/**
 * Dashboard — Main page.
 *
 * Orchestrates the input form, loading state, error display,
 * and result card.
 */
export default function Dashboard() {
  const [result, setResult] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  return (
    <div className="min-h-screen flex flex-col">
      {/* ───── Header ───── */}
      <header className="relative border-b border-astra-border/60 bg-astra-surface/40 backdrop-blur-md">
        <div className="max-w-3xl mx-auto px-6 py-5 flex items-center gap-4">
          {/* Logo mark */}
          <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-astra-accent to-astra-cyan flex items-center justify-center shadow-lg shadow-astra-accent-glow animate-pulse-glow">
            <span className="text-lg font-black text-white">A</span>
          </div>
          <div>
            <h1 className="text-xl font-extrabold tracking-tight text-transparent bg-clip-text bg-gradient-to-r from-astra-accent-light to-astra-cyan">
              ASTRA AI Detection Dashboard
            </h1>
            <p className="text-xs text-astra-text-muted mt-0.5">
              Stylometry &amp; Suspicion Scoring — Mini Edition
            </p>
          </div>
        </div>
      </header>

      {/* ───── Main content ───── */}
      <main className="flex-1 w-full max-w-3xl mx-auto px-6 py-10 flex flex-col gap-8">
        {/* Input form */}
        <InputForm
          onResult={(data) => {
            setError('')
            setResult(data)
          }}
          onError={setError}
          onLoading={setLoading}
        />

        {/* Error message */}
        {error && (
          <div className="animate-fade-in-up rounded-xl border border-red-500/30 bg-red-500/10 px-5 py-3 text-sm text-red-400 flex items-center gap-2">
            <span>⚠</span> {error}
          </div>
        )}

        {/* Loading spinner */}
        {loading && (
          <div className="flex justify-center py-8">
            <div className="w-10 h-10 rounded-full border-[3px] border-astra-accent/30 border-t-astra-accent spinner" />
          </div>
        )}

        {/* Results */}
        {!loading && result && <ResultCard result={result} />}
      </main>

      {/* ───── Footer ───── */}
      <footer className="border-t border-astra-border/40 py-4">
        <p className="text-center text-xs text-astra-text-muted">
          ASTRA Mini &bull; Built with FastAPI &amp; React &bull; {new Date().getFullYear()}
        </p>
      </footer>
    </div>
  )
}
