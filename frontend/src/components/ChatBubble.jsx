import { Volume2, VolumeX, Globe } from 'lucide-react'
import SourceCard  from './SourceCard'
import FeedbackBar from './FeedbackBar'
import { LANG_NAMES } from '../utils/languages'

function formatAnswer(text) {
  // Very lightweight markdown-ish render (no extra lib)
  return text
    .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
    .replace(/\*(.*?)\*/g,     '<em>$1</em>')
    .replace(/^• /gm,          '&bull; ')
    .split('\n')
    .map(line => `<p>${line || '&nbsp;'}</p>`)
    .join('')
}

export default function ChatBubble({ msg, onFeedback, onSpeak, isSpeaking }) {
  const isUser = msg.role === 'user'

  if (isUser) {
    return (
      <div className="flex justify-end animate-slide-up">
        <div className="max-w-[75%] px-4 py-3 rounded-2xl rounded-tr-sm
                        bg-gradient-to-br from-brand-600 to-brand-700
                        text-white text-sm leading-relaxed shadow-lg shadow-brand-900/30">
          {msg.content}
        </div>
      </div>
    )
  }

  return (
    <div className="flex items-start gap-3 animate-slide-up">
      {/* Avatar */}
      <div className="w-8 h-8 rounded-full bg-gradient-to-br from-brand-500 to-accent-500
                      flex items-center justify-center text-white text-xs font-bold shrink-0 mt-0.5">
        AI
      </div>

      {/* Bubble */}
      <div className={`max-w-[82%] glass rounded-2xl rounded-tl-sm px-4 py-3 text-sm
                       ${msg.isError ? 'border-red-800/50 text-red-300' : 'text-slate-200'}`}>

        {/* Language badge */}
        {msg.detectedLanguage && msg.detectedLanguage !== 'en' && (
          <div className="flex items-center gap-1 text-xs text-brand-400 mb-2">
            <Globe size={11} />
            Detected: {LANG_NAMES[msg.detectedLanguage] || msg.detectedLanguage}
            {msg.translatedQuery && (
              <span className="text-slate-500 ml-1">
                (translated to English for search)
              </span>
            )}
          </div>
        )}

        {/* Answer */}
        <div
          className="answer-content leading-relaxed"
          dangerouslySetInnerHTML={{ __html: formatAnswer(msg.content) }}
        />

        {/* Sources */}
        <SourceCard sources={msg.sources} />

        {/* Controls row */}
        {!msg.isError && (
          <div className="flex items-center justify-between mt-2">
            {/* TTS button */}
            <button
              onClick={() => onSpeak(msg.content, msg.detectedLanguage || 'en')}
              className="flex items-center gap-1 text-xs text-slate-500 hover:text-brand-300
                         transition-colors px-2 py-1 rounded-lg hover:bg-brand-900/30"
              title="Read aloud"
            >
              {isSpeaking
                ? <><VolumeX size={13} /> Stop</>
                : <><Volume2 size={13} /> Listen</>}
            </button>

            {/* Feedback */}
            <FeedbackBar onSubmit={(rating) => onFeedback(msg.messageIndex, rating)} />
          </div>
        )}
      </div>
    </div>
  )
}
