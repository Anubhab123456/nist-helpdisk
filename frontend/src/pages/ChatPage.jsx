import { useEffect, useRef, useState, useCallback } from 'react'
import { Send, Trash2, Sparkles } from 'lucide-react'
import Header             from '../components/Header'
import ChatBubble         from '../components/ChatBubble'
import TypingIndicator    from '../components/TypingIndicator'
import VoiceButton        from '../components/VoiceButton'
import SuggestedQuestions from '../components/SuggestedQuestions'
import LanguagePicker     from '../components/LanguagePicker'
import { useChat }        from '../hooks/useChat'
import { useSpeech }      from '../hooks/useSpeech'
import { LANG_TO_BCP47 }  from '../utils/languages'

export default function ChatPage() {
  const { messages, isLoading, sessionId, sendMessage, giveFeedback, clearMessages } = useChat()
  const {
    isSupported, isListening, isSpeaking, transcript,
    startListening, stopListening, speak, stopSpeaking, setTranscript,
  } = useSpeech()

  const [input,    setInput]    = useState('')
  const [language, setLanguage] = useState('auto')
  const bottomRef              = useRef(null)
  const inputRef               = useRef(null)

  // Auto-scroll
  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages, isLoading])

  // Populate input from voice transcript
  useEffect(() => {
    if (transcript) setInput(transcript)
  }, [transcript])

  const handleSend = useCallback(async () => {
    const text = input.trim()
    if (!text || isLoading) return
    setInput('')
    setTranscript('')
    await sendMessage(text, language === 'auto' ? null : language)
    inputRef.current?.focus()
  }, [input, isLoading, language, sendMessage, setTranscript])

  const handleKey = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); handleSend() }
  }

  const toggleVoice = () => {
    if (isListening) {
      stopListening()
    } else {
      const bcp = language !== 'auto' ? (LANG_TO_BCP47[language] || 'en-US') : 'en-US'
      startListening(bcp)
    }
  }

  const handleSpeak = (text, langCode) => {
    if (isSpeaking) { stopSpeaking(); return }
    const bcp = LANG_TO_BCP47[langCode] || 'en-US'
    speak(text, bcp)
  }

  const showWelcome = messages.length === 0 && !isLoading

  return (
    <div className="flex flex-col h-screen relative z-10">
      <Header />

      {/* Background glow */}
      <div className="fixed top-20 left-1/2 -translate-x-1/2 w-96 h-96
                      bg-brand-700/10 rounded-full blur-3xl pointer-events-none" />

      {/* Messages area */}
      <div className="flex-1 overflow-y-auto px-4 py-6 space-y-5">
        <div className="max-w-3xl mx-auto w-full">

          {/* Welcome screen */}
          {showWelcome && (
            <div className="text-center py-16 animate-fade-in">
              <div className="w-20 h-20 rounded-2xl bg-gradient-to-br from-brand-500 to-accent-500
                              flex items-center justify-center mx-auto mb-6
                              shadow-2xl shadow-brand-900/50">
                <Sparkles size={36} className="text-white" />
              </div>
              <h1 className="font-display text-3xl font-bold text-white mb-3">
                Hi, I'm the NIST AI Assistant
              </h1>
              <p className="text-slate-400 max-w-md mx-auto leading-relaxed mb-8">
                Ask me anything about admissions, courses, fees, placements, hostel,
                faculty, or any other NIST University topic — in any language.
              </p>
              <SuggestedQuestions onSelect={(q) => { setInput(q); inputRef.current?.focus() }} />
            </div>
          )}

          {/* Message list */}
          {messages.map((msg) => (
            <ChatBubble
              key={msg.id}
              msg={msg}
              onFeedback={(idx, rating) => giveFeedback(idx, rating)}
              onSpeak={handleSpeak}
              isSpeaking={isSpeaking}
            />
          ))}

          {isLoading && <TypingIndicator />}
          <div ref={bottomRef} />
        </div>
      </div>

      {/* Suggested questions while chatting */}
      {messages.length > 0 && !isLoading && (
        <div className="max-w-3xl mx-auto w-full">
          <SuggestedQuestions onSelect={(q) => { setInput(q); inputRef.current?.focus() }} />
        </div>
      )}

      {/* Input bar */}
      <div className="border-t border-brand-900/40 glass px-4 py-4">
        <div className="max-w-3xl mx-auto">
          {/* Controls row */}
          <div className="flex items-center gap-2 mb-2">
            <LanguagePicker value={language} onChange={setLanguage} />

            {messages.length > 0 && (
              <button
                onClick={clearMessages}
                className="ml-auto flex items-center gap-1.5 text-xs text-slate-500
                           hover:text-red-400 transition-colors px-2 py-1 rounded-lg
                           hover:bg-red-900/20"
              >
                <Trash2 size={13} /> Clear chat
              </button>
            )}
          </div>

          {/* Text input row */}
          <div className="flex items-end gap-2">
            <div className="flex-1 relative">
              <textarea
                ref={inputRef}
                rows={1}
                value={input}
                onChange={(e) => setInput(e.target.value)}
                onKeyDown={handleKey}
                placeholder={isListening ? '🎙️ Listening…' : 'Ask anything about NIST University…'}
                className="w-full resize-none rounded-2xl px-4 py-3 pr-4 text-sm
                           bg-brand-950/70 border border-brand-800/50
                           text-slate-100 placeholder-slate-600
                           focus:outline-none focus:border-brand-600 focus:glow-ring
                           transition-all max-h-32 leading-relaxed"
                style={{ minHeight: '48px' }}
              />
            </div>

            {/* Voice button */}
            {isSupported && (
              <VoiceButton
                isListening={isListening}
                onClick={toggleVoice}
                disabled={isLoading}
              />
            )}

            {/* Send button */}
            <button
              onClick={handleSend}
              disabled={!input.trim() || isLoading}
              className="w-10 h-10 rounded-xl bg-brand-600 hover:bg-brand-500
                         flex items-center justify-center text-white
                         transition-all duration-200 disabled:opacity-40 disabled:cursor-not-allowed
                         hover:shadow-lg hover:shadow-brand-900/50 active:scale-95"
            >
              <Send size={17} />
            </button>
          </div>

          <p className="text-center text-xs text-slate-600 mt-2">
            Session: <span className="font-mono">{sessionId.slice(0, 8)}</span>
            &ensp;·&ensp;AI may make mistakes – verify important information with NIST directly
          </p>
        </div>
      </div>
    </div>
  )
}
