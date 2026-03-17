/**
 * useSpeech.js – Web Speech API hook
 * Provides: startListening, stopListening, speak, isListening, isSpeaking, transcript, error
 */
import { useState, useRef, useCallback, useEffect } from 'react'

const SpeechRecognition =
  window.SpeechRecognition || window.webkitSpeechRecognition

export function useSpeech() {
  const [isListening, setIsListening]   = useState(false)
  const [isSpeaking, setIsSpeaking]     = useState(false)
  const [transcript, setTranscript]     = useState('')
  const [error, setError]               = useState(null)
  const [isSupported] = useState(!!SpeechRecognition)

  const recognitionRef = useRef(null)
  const synthRef       = useRef(window.speechSynthesis)

  // ── Init recognition ──────────────────────────────────────────────────────
  useEffect(() => {
    if (!SpeechRecognition) return
    const rec = new SpeechRecognition()
    rec.continuous     = false
    rec.interimResults = true
    rec.lang           = 'en-US'   // default; overridden per call

    rec.onresult = (e) => {
      const t = Array.from(e.results)
        .map((r) => r[0].transcript)
        .join('')
      setTranscript(t)
    }
    rec.onend  = () => setIsListening(false)
    rec.onerror = (e) => {
      setError(e.error)
      setIsListening(false)
    }
    recognitionRef.current = rec

    return () => { rec.abort() }
  }, [])

  // ── startListening ────────────────────────────────────────────────────────
  const startListening = useCallback((lang = 'en-US') => {
    if (!recognitionRef.current) { setError('Speech recognition not supported'); return }
    setTranscript('')
    setError(null)
    recognitionRef.current.lang = lang
    try {
      recognitionRef.current.start()
      setIsListening(true)
    } catch {
      // Already started; ignore
    }
  }, [])

  // ── stopListening ─────────────────────────────────────────────────────────
  const stopListening = useCallback(() => {
    recognitionRef.current?.stop()
    setIsListening(false)
  }, [])

  // ── speak ─────────────────────────────────────────────────────────────────
  const speak = useCallback((text, lang = 'en-US') => {
    if (!synthRef.current || !text) return
    synthRef.current.cancel()
    const utter    = new SpeechSynthesisUtterance(text)
    utter.lang     = lang
    utter.rate     = 0.95
    utter.pitch    = 1.0
    utter.onstart  = () => setIsSpeaking(true)
    utter.onend    = () => setIsSpeaking(false)
    utter.onerror  = () => setIsSpeaking(false)
    synthRef.current.speak(utter)
  }, [])

  const stopSpeaking = useCallback(() => {
    synthRef.current?.cancel()
    setIsSpeaking(false)
  }, [])

  // Map detected language code → BCP-47 for Web Speech API
  const langCodeToBCP47 = (code) => {
    const map = {
      en: 'en-US', hi: 'hi-IN', kn: 'kn-IN', te: 'te-IN',
      ta: 'ta-IN', ml: 'ml-IN', bn: 'bn-IN', mr: 'mr-IN',
      gu: 'gu-IN', pa: 'pa-IN', or: 'or-IN', fr: 'fr-FR',
      de: 'de-DE', es: 'es-ES', ja: 'ja-JP', ko: 'ko-KR',
    }
    return map[code] || 'en-US'
  }

  return {
    isSupported,
    isListening,
    isSpeaking,
    transcript,
    error,
    startListening,
    stopListening,
    speak,
    stopSpeaking,
    langCodeToBCP47,
    setTranscript,
  }
}
