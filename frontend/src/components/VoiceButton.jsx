import { Mic, MicOff, Loader2 } from 'lucide-react'

export default function VoiceButton({ isListening, onClick, disabled }) {
  return (
    <button
      onClick={onClick}
      disabled={disabled}
      title={isListening ? 'Stop recording' : 'Voice input'}
      className={`relative w-10 h-10 rounded-xl flex items-center justify-center
                  transition-all duration-200 disabled:opacity-40
                  ${isListening
                    ? 'bg-red-500/20 border border-red-500/60 text-red-400'
                    : 'bg-brand-900/60 border border-brand-700/50 text-brand-300 hover:border-brand-500 hover:text-white'}`}
    >
      {isListening && (
        <span className="absolute inset-0 rounded-xl border border-red-500/60 animate-ping" />
      )}
      {isListening ? <MicOff size={18} /> : <Mic size={18} />}
    </button>
  )
}
