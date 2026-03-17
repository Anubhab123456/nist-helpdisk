const QUESTIONS = [
  'What B.Tech courses does NIST offer?',
  'What is the fee structure?',
  'Tell me about placement statistics',
  'How to apply for admission?',
  'Hostel facilities at NIST?',
  'Contact details for admissions office',
]

export default function SuggestedQuestions({ onSelect }) {
  return (
    <div className="px-4 pb-2">
      <p className="text-xs text-slate-500 mb-2 font-medium tracking-wide uppercase">
        Quick Questions
      </p>
      <div className="flex flex-wrap gap-2">
        {QUESTIONS.map((q) => (
          <button
            key={q}
            onClick={() => onSelect(q)}
            className="px-3 py-1.5 rounded-xl text-xs
                       bg-brand-950/70 border border-brand-800/50
                       text-brand-300 hover:text-white hover:border-brand-600/70
                       hover:bg-brand-900/60 transition-all duration-150
                       hover:shadow-sm hover:shadow-brand-900/30"
          >
            {q}
          </button>
        ))}
      </div>
    </div>
  )
}
