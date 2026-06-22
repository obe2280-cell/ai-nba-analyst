"use client"

import Image from "next/image"
import { useState } from "react"

export default function Home() {
  const [question, setQuestion] = useState("")
  const [response, setResponse] = useState("")
  const [loading, setLoading] = useState(false)

  const askAI = async () => {
    if (!question.trim()) return

    setLoading(true)

    try {
      const res = await fetch(
        `http://127.0.0.1:8000/ask?question=${encodeURIComponent(question)}`
      )

      const data = await res.json()

      setResponse(data.response || data.error)
    } catch (error) {
      setResponse("Error connecting to backend.")
    }

    setLoading(false)
  }

  return (
    <main className="min-h-screen bg-black text-white p-8 max-w-4xl mx-auto">
      <h1 className="text-4xl font-bold mb-6">
        AI NBA Analyst
      </h1>

      <input
        type="text"
        value={question}
        onChange={(e) => setQuestion(e.target.value)}
        placeholder="Ask an NBA question..."
        className="border border-gray-700 bg-gray-900 text-white p-3 w-full rounded"
      />

      <button
        onClick={askAI}
        className="mt-4 bg-blue-600 hover:bg-blue-700 px-4 py-2 rounded"
      >
        Ask AI
      </button>

      {loading && (
        <p className="mt-4">
          Thinking...
        </p>
      )}

      {response && (
        <div className="mt-6 border border-gray-700 bg-gray-900 p-4 rounded">
          <h2 className="font-bold mb-2">
            AI Response
          </h2>

          <p>{response}</p>
        </div>
      )}
    </main>
  )
}