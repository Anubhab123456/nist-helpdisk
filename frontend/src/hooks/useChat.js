/**
 * useChat.js – Manages conversation state and API calls
 */
import { useState, useCallback, useRef } from 'react'
import { sendChat, submitFeedback } from '../utils/api'
import toast from 'react-hot-toast'
import { v4 as uuid } from '../utils/uuid'

export function useChat() {
  const [messages, setMessages]     = useState([])
  const [isLoading, setIsLoading]   = useState(false)
  const [sessionId]                 = useState(() => uuid())
  const abortRef                    = useRef(null)

  const addMessage = (msg) =>
    setMessages((prev) => [...prev, { ...msg, id: uuid(), timestamp: new Date() }])

  const sendMessage = useCallback(async (text, lang = null) => {
    if (!text.trim() || isLoading) return

    addMessage({ role: 'user', content: text })
    setIsLoading(true)

    try {
      const { data } = await sendChat(text, sessionId, lang)
      addMessage({
        role: 'assistant',
        content: data.answer,
        detectedLanguage: data.detected_language,
        translatedQuery: data.translated_query,
        sources: data.sources || [],
        messageIndex: messages.length + 1,
      })
    } catch (err) {
      const msg =
        err.response?.data?.detail ||
        'Unable to reach the helpdesk. Is the backend running?'
      toast.error(msg)
      addMessage({
        role: 'assistant',
        content: '⚠️ ' + msg,
        isError: true,
        sources: [],
      })
    } finally {
      setIsLoading(false)
    }
  }, [isLoading, messages.length, sessionId])

  const giveFeedback = useCallback(async (messageIndex, rating, comment) => {
    try {
      await submitFeedback(sessionId, messageIndex, rating, comment)
      toast.success('Thanks for your feedback! 🙏')
    } catch {
      toast.error('Could not submit feedback.')
    }
  }, [sessionId])

  const clearMessages = useCallback(() => setMessages([]), [])

  return { messages, isLoading, sessionId, sendMessage, giveFeedback, clearMessages }
}
