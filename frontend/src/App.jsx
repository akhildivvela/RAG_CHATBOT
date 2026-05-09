import { useEffect, useRef, useState } from "react";

const API_BASE = import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000";

const starters = [
  "Summarize the most important points from my documents.",
  "What specific facts are cited about the main topic?",
  "Find any risks, deadlines, or action items in the uploaded files."
];

function App() {
  const [messages, setMessages] = useState([
    {
      role: "assistant",
      content:
        "Ask a question about your indexed documents and I'll answer only from retrieved context with citations."
    }
  ]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [status, setStatus] = useState({ ok: false, indexReady: false });
  const messagesEndRef = useRef(null);

  useEffect(() => {
    fetch(`${API_BASE}/api/health`)
      .then((response) => response.json())
      .then((data) => setStatus(data))
      .catch(() => setStatus({ ok: false, indexReady: false }));
  }, []);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, loading]);

  async function sendMessage(seedMessage) {
    const message = (seedMessage ?? input).trim();
    if (!message || loading) {
      return;
    }

    setMessages((current) => [...current, { role: "user", content: message }]);
    setInput("");
    setLoading(true);

    try {
      const response = await fetch(`${API_BASE}/api/chat`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ message })
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Something went wrong.");
      }

      setMessages((current) => [
        ...current,
        { role: "assistant", content: data.answer }
      ]);
    } catch (error) {
      setMessages((current) => [
        ...current,
        {
          role: "assistant",
          content: error.message || "The backend is unavailable right now."
        }
      ]);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="shell">
      <div className="ambient ambient-left" />
      <div className="ambient ambient-right" />

      <main className="app">
        <section className="hero">
          <div className="badge">Hybrid Retrieval</div>
          <h1>Grounded answers with a sharper interface.</h1>
          <p>
            A React client for your BM25 + embedding RAG stack, designed to feel
            crisp, focused, and production-ready.
          </p>

          <div className="status-row">
            <div className={`status-pill ${status.ok ? "live" : "down"}`}>
              API {status.ok ? "online" : "offline"}
            </div>
            <div className={`status-pill ${status.indexReady ? "live" : "warn"}`}>
              Index {status.indexReady ? "ready" : "missing"}
            </div>
          </div>
        </section>

        <section className="layout">
          <aside className="sidebar card">
            <h2>Starter prompts</h2>
            <p>Use one of these to quickly validate retrieval quality.</p>
            <div className="starter-list">
              {starters.map((starter) => (
                <button
                  key={starter}
                  className="starter"
                  onClick={() => sendMessage(starter)}
                  type="button"
                >
                  {starter}
                </button>
              ))}
            </div>

            <div className="stack-note">
              <span>Stack</span>
              <strong>React + Vite + FastAPI</strong>
            </div>
          </aside>

          <section className="chat card">
            <div className="chat-header">
              <div>
                <h2>Document Copilot</h2>
                <p>Citation-first answers from your indexed corpus.</p>
              </div>
            </div>

            <div className="messages">
              {messages.map((message, index) => (
                <article
                  key={`${message.role}-${index}`}
                  className={`message ${message.role}`}
                >
                  <div className="message-label">
                    {message.role === "assistant" ? "Assistant" : "You"}
                  </div>
                  <p>{message.content}</p>
                </article>
              ))}

              {loading ? (
                <article className="message assistant loading">
                  <div className="message-label">Assistant</div>
                  <p>Searching the index and drafting a grounded answer...</p>
                </article>
              ) : null}

              <div ref={messagesEndRef} />
            </div>

            <form
              className="composer"
              onSubmit={(event) => {
                event.preventDefault();
                sendMessage();
              }}
            >
              <textarea
                value={input}
                onChange={(event) => setInput(event.target.value)}
                placeholder="Ask about your PDFs, notes, or markdown files..."
                rows={3}
              />
              <button type="submit" disabled={loading}>
                {loading ? "Thinking..." : "Send"}
              </button>
            </form>
          </section>
        </section>
      </main>
    </div>
  );
}

export default App;
