import { useState } from 'react'
import { Star } from 'lucide-react'

export default function FeedbackBar({ onSubmit }) {
  const [hovered,   setHovered]   = useState(0)
  const [selected,  setSelected]  = useState(0)
  const [submitted, setSubmitted] = useState(false)

  if (submitted) {
    return (
      <p className="text-xs text-brand-400 mt-2 italic">
        ✓ Feedback recorded — thank you!
      </p>
    )
  }

  return (
    <div className="flex items-center gap-2 mt-3 pt-2 border-t border-brand-900/30">
      <span className="text-xs text-slate-500">Was this helpful?</span>
      <div className="flex gap-0.5">
        {[1, 2, 3, 4, 5].map((v) => (
          <button
            key={v}
            onClick={() => {
              setSelected(v)
              onSubmit(v)
              setSubmitted(true)
            }}
            onMouseEnter={() => setHovered(v)}
            onMouseLeave={() => setHovered(0)}
            className="p-0.5 transition-transform hover:scale-110"
          >
            <Star
              size={14}
              className={
                v <= (hovered || selected)
                  ? 'fill-accent-500 stroke-accent-500'
                  : 'stroke-slate-600'
              }
            />
          </button>
        ))}
      </div>
    </div>
  )
}
