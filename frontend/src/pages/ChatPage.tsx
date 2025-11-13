import { useState } from 'react'
import axios from 'axios'

interface Message {
  role: string
  content: string
  citations?: any[]
}

export default function ChatPage() {
  const [messages, setMessages] = useState<Message[]>([])
  const [input, setInput] = useState('')
  const [loading, setLoading] = useState(false)
  const [temporalDate, setTemporalDate] = useState('')

  const sendMessage = async () => {
    if (!input.trim()) return

    const userMessage = { role: 'user', content: input }
    setMessages(prev => [...prev, userMessage])
    setInput('')
    setLoading(true)

    try {
      const response = await axios.post('/api/chat', {
        query: input,
        temporal_date: temporalDate || null,
        mode: 'standard'
      })

      const assistantMessage = {
        role: 'assistant',
        content: response.data.answer,
        citations: response.data.citations
      }
      setMessages(prev => [...prev, assistantMessage])
    } catch (error: any) {
      const errorMessage = {
        role: 'assistant',
        content: `Error: ${error.response?.data?.detail || error.message}`
      }
      setMessages(prev => [...prev, errorMessage])
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="max-w-5xl mx-auto p-6">
      <div className="bg-white rounded-lg shadow-lg">
        <div className="p-4 border-b">
          <h1 className="text-2xl font-bold text-gray-800">Compliance Chat</h1>
          <div className="mt-2">
            <label className="text-sm text-gray-600">Temporal Filter (optional):</label>
            <input
              type="date"
              value={temporalDate}
              onChange={(e) => setTemporalDate(e.target.value)}
              className="ml-2 px-3 py-1 border rounded"
            />
          </div>
        </div>

        <div className="h-96 overflow-y-auto p-4 space-y-4">
          {messages.length === 0 && (
            <div className="text-center text-gray-500 mt-20">
              <p className="text-lg">Welcome to PolicyGuard 2.0!</p>
              <p className="text-sm mt-2">Ask questions about your compliance policies</p>
            </div>
          )}

          {messages.map((msg, idx) => (
            <div key={idx} className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}>
              <div className={`max-w-xl px-4 py-2 rounded-lg ${
                msg.role === 'user' 
                  ? 'bg-blue-600 text-white' 
                  : 'bg-gray-100 text-gray-800'
              }`}>
                <p className="whitespace-pre-wrap">{msg.content}</p>
                {msg.citations && msg.citations.length > 0 && (
                  <div className="mt-3 pt-3 border-t border-gray-300">
                    <p className="text-xs font-semibold mb-2">Sources:</p>
                    {msg.citations.map((citation: any, cidx: number) => (
                      <div key={cidx} className="text-xs mb-2 p-2 bg-white rounded">
                        <strong>[{cidx + 1}]</strong> {citation.policy_name} v{citation.policy_version}
                        <br />
                        <span className="text-gray-600">Effective: {citation.effective_date}</span>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            </div>
          ))}

          {loading && (
            <div className="flex justify-start">
              <div className="bg-gray-100 px-4 py-2 rounded-lg">
                <p className="text-gray-600">Thinking...</p>
              </div>
            </div>
          )}
        </div>

        <div className="p-4 border-t">
          <div className="flex space-x-2">
            <input
              type="text"
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyPress={(e) => e.key === 'Enter' && sendMessage()}
              placeholder="Ask about compliance policies..."
              className="flex-1 px-4 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
              disabled={loading}
            />
            <button
              onClick={sendMessage}
              disabled={loading}
              className="px-6 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:bg-gray-400"
            >
              Send
            </button>
          </div>
        </div>
      </div>
    </div>
  )
}
