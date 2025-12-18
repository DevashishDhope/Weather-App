import { useState } from 'react'
import './App.css'

function App() {
  const [query, setQuery] = useState('')
  const [response, setResponse] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)

  const handleSearch = async (e) => {
    e.preventDefault()
    if (!query.trim()) return

    setLoading(true)
    setError(null)
    setResponse(null)

    try {
      const res = await fetch('/chat', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ query }),
      })

      if (!res.ok) {
        const errorData = await res.json().catch(() => ({ detail: `Connection Error (${res.status})` }));
        throw new Error(errorData.detail || 'Internal Server Error');
      }

      const data = await res.json()
      setResponse(data.response)
    } catch (err) {
      console.error('Fetch error details:', err)
      setError(err.message || 'Something went wrong. Please check your internet or try again later.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="container">
      <div className="glass-card">
        <h1>Weather Forecast</h1>
        <p className="subtitle">Ask for the weather in any city.</p>

        <form onSubmit={handleSearch} className="search-form">
          <input
            type="text"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="e.g. Weather in Pune"
            disabled={loading}
          />
          <button type="submit" disabled={loading || !query.trim()}>
            {loading ? <span className="loader"></span> : 'Send'}
          </button>
        </form>

        {error && (
          <div className="error fade-in">
            {error}
          </div>
        )}

        {response && (
          <div className="result-area fade-in">
            <p className="response-text">{response}</p>
          </div>
        )}
      </div>
    </div>
  )
}

export default App
