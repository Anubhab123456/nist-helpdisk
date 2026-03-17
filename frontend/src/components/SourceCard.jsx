import { ExternalLink, BookOpen } from 'lucide-react'

export default function SourceCard({ sources }) {
  if (!sources?.length) return null
  return (
    <div className="mt-3 pt-3 border-t border-brand-900/40">
      <p className="text-xs text-slate-500 mb-2 flex items-center gap-1">
        <BookOpen size={11} /> Sources
      </p>
      <div className="flex flex-wrap gap-2">
        {sources.map((src, i) => (
          <a
            key={i}
            href={src.url}
            target="_blank"
            rel="noopener noreferrer"
            className="flex items-center gap-1 px-2.5 py-1 rounded-lg
                       bg-brand-950/70 border border-brand-800/40
                       text-xs text-brand-300 hover:text-white
                       hover:border-brand-600/60 transition-all"
          >
            {src.title}
            <ExternalLink size={10} className="opacity-60" />
          </a>
        ))}
      </div>
    </div>
  )
}
