import { Globe } from 'lucide-react'
import { LANGUAGES } from '../utils/languages'

export default function LanguagePicker({ value, onChange }) {
  return (
    <div className="relative">
      <Globe size={14} className="absolute left-3 top-1/2 -translate-y-1/2 text-brand-400 pointer-events-none" />
      <select
        value={value}
        onChange={(e) => onChange(e.target.value)}
        className="appearance-none pl-8 pr-3 py-2 h-10 rounded-xl text-sm
                   bg-brand-950/60 border border-brand-800/50
                   text-slate-300 focus:outline-none focus:border-brand-600
                   cursor-pointer transition-colors"
      >
        {LANGUAGES.map((l) => (
          <option key={l.code} value={l.code}>
            {l.flag} {l.name}
          </option>
        ))}
      </select>
    </div>
  )
}
