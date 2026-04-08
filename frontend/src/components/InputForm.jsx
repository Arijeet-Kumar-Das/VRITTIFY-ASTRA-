import { useState } from 'react'
import axios from 'axios'

const API_URL = 'http://localhost:8000'

/**
 * InputForm — Text input with Analyze button and Sample Text loader.
 *
 * Props:
 *   onResult(data)  – callback fired with the analysis response
 *   onError(msg)    – callback fired when an error occurs
 *   onLoading(bool) – callback to toggle loading state
 */
export default function InputForm({ onResult, onError, onLoading }) {
  const [text, setText] = useState('')

  /** Load the pre-built sample text from the backend */
  const loadSample = async () => {
    try {
      const { data } = await axios.get(`${API_URL}/sample-text`)
      setText(data.text)
    } catch {
      onError('Failed to load sample text.')
    }
  }

  /** Validate & submit the text for analysis */
  const handleSubmit = async () => {
    // Client-side empty check
    if (!text.trim()) {
      onError('Please enter some text before analyzing.')
      return
    }

    onLoading(true)
    onError('')

    try {
      const { data } = await axios.post(`${API_URL}/analyze`, { text })
      onResult(data)
    } catch (err) {
      const msg =
        err.response?.data?.detail ||
        'Unable to reach the analysis server. Is the backend running?'
      onError(msg)
    } finally {
      onLoading(false)
    }
  }

  return (
    <div className="animate-fade-in-up">
      {/* Card wrapper */}
      <div className="relative rounded-2xl border border-astra-border bg-astra-card/60 backdrop-blur-xl p-6 shadow-lg">
        {/* Glow border accent */}
        <div className="absolute -inset-px rounded-2xl bg-gradient-to-r from-astra-accent/20 via-transparent to-astra-cyan/20 pointer-events-none" />

        <div className="relative z-10">
          {/* Label row */}
          <div className="flex items-center justify-between mb-3">
            <label
              htmlFor="assignment-text"
              className="text-sm font-semibold tracking-wide text-astra-text-muted uppercase"
            >
              Assignment Text
            </label>
            <button
              type="button"
              onClick={loadSample}
              className="text-xs font-medium px-3 py-1 rounded-full border border-astra-accent/40 text-astra-accent-light hover:bg-astra-accent/10 transition-colors cursor-pointer"
            >
              ✦ Load Sample
            </button>
          </div>

          {/* Textarea */}
          <textarea
            id="assignment-text"
            rows={8}
            value={text}
            onChange={(e) => setText(e.target.value)}
            placeholder="Paste student assignment text here…"
            className="w-full rounded-xl bg-astra-bg/80 border border-astra-border text-astra-text placeholder-astra-text-muted/50 p-4 text-sm leading-relaxed resize-none focus:outline-none focus:ring-2 focus:ring-astra-accent/50 transition-shadow"
          />

          {/* Character count */}
          <p className="text-right text-xs text-astra-text-muted mt-1 mb-4">
            {text.length} characters
          </p>

          {/* Analyze button */}
          <button
            type="button"
            onClick={handleSubmit}
            className="w-full py-3 rounded-xl font-semibold text-white bg-gradient-to-r from-astra-accent to-indigo-500 hover:from-indigo-500 hover:to-astra-accent shadow-lg shadow-astra-accent-glow transition-all duration-300 hover:scale-[1.01] active:scale-[0.99] cursor-pointer"
          >
            🔍 Analyze Text
          </button>
        </div>
      </div>
    </div>
  )
}
