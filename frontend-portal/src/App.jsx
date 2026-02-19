import { useState, useEffect, useRef } from 'react'

const API = 'http://localhost:8001'

// Corporate color palette — intentionally bland and believable
const styles = `
  @import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@300;400;500;600&family=IBM+Plex+Mono:wght@400;500&display=swap');

  *, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }

  :root {
    --navy: #1a2b4a;
    --navy-light: #243a5e;
    --navy-dim: #162238;
    --blue: #0078d4;
    --blue-light: #106ebe;
    --blue-glow: rgba(0,120,212,0.15);
    --white: #ffffff;
    --off-white: #f8f9fa;
    --gray-100: #f3f4f6;
    --gray-200: #e5e7eb;
    --gray-400: #9ca3af;
    --gray-600: #6b7280;
    --gray-800: #1f2937;
    --green: #107c41;
    --green-light: #e8f5e9;
    --text: #1a1a2e;
    --text-dim: #6b7280;
    --border: #e5e7eb;
    --shadow: 0 1px 3px rgba(0,0,0,0.1), 0 1px 2px rgba(0,0,0,0.06);
    --shadow-md: 0 4px 6px rgba(0,0,0,0.07), 0 2px 4px rgba(0,0,0,0.05);
    --shadow-lg: 0 10px 15px rgba(0,0,0,0.1), 0 4px 6px rgba(0,0,0,0.05);
    --font: 'IBM Plex Sans', sans-serif;
    --font-mono: 'IBM Plex Mono', monospace;
  }

  html, body, #root { height: 100%; background: var(--gray-100); font-family: var(--font); }

  .portal-wrap {
    min-height: 100vh;
    display: flex;
    flex-direction: column;
    background: var(--gray-100);
  }

  /* ── TOP NAV ── */
  .nav {
    background: var(--navy);
    padding: 0 32px;
    height: 56px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    box-shadow: 0 2px 8px rgba(0,0,0,0.3);
  }

  .nav-brand {
    display: flex;
    align-items: center;
    gap: 12px;
  }

  .nav-logo {
    width: 32px; height: 32px;
    background: var(--blue);
    border-radius: 6px;
    display: flex; align-items: center; justify-content: center;
    font-size: 16px; font-weight: 700;
    color: white;
    font-family: var(--font);
    letter-spacing: -1px;
  }

  .nav-company {
    font-size: 16px;
    font-weight: 600;
    color: white;
    letter-spacing: 0.5px;
  }

  .nav-company span {
    color: #90CAF9;
    font-weight: 300;
  }

  .nav-right {
    display: flex;
    align-items: center;
    gap: 20px;
  }

  .nav-badge {
    font-size: 11px;
    background: rgba(255,255,255,0.1);
    color: rgba(255,255,255,0.7);
    padding: 3px 10px;
    border-radius: 12px;
    font-family: var(--font-mono);
    letter-spacing: 0.5px;
  }

  .nav-status {
    display: flex;
    align-items: center;
    gap: 6px;
    font-size: 12px;
    color: rgba(255,255,255,0.6);
  }

  .status-dot-online {
    width: 7px; height: 7px;
    border-radius: 50%;
    background: #4ade80;
    box-shadow: 0 0 6px #4ade80;
    animation: blink 2s ease-in-out infinite;
  }

  @keyframes blink {
    0%, 100% { opacity: 1; }
    50% { opacity: 0.5; }
  }

  /* ── HERO BANNER ── */
  .hero {
    background: linear-gradient(135deg, var(--navy-light) 0%, var(--navy) 100%);
    padding: 28px 32px;
    color: white;
    border-bottom: 3px solid var(--blue);
  }

  .hero-inner {
    max-width: 900px;
    margin: 0 auto;
    display: flex;
    align-items: center;
    gap: 20px;
  }

  .hero-icon {
    width: 52px; height: 52px;
    background: var(--blue);
    border-radius: 12px;
    display: flex; align-items: center; justify-content: center;
    font-size: 24px;
    flex-shrink: 0;
    box-shadow: 0 4px 12px rgba(0,120,212,0.4);
  }

  .hero-text h1 {
    font-size: 22px;
    font-weight: 600;
    margin-bottom: 4px;
  }

  .hero-text p {
    font-size: 13px;
    color: rgba(255,255,255,0.65);
    line-height: 1.5;
  }

  .hero-chips {
    display: flex;
    gap: 8px;
    margin-top: 10px;
    flex-wrap: wrap;
  }

  .hero-chip {
    font-size: 11px;
    background: rgba(255,255,255,0.1);
    border: 1px solid rgba(255,255,255,0.15);
    color: rgba(255,255,255,0.7);
    padding: 3px 10px;
    border-radius: 12px;
  }

  /* ── MAIN LAYOUT ── */
  .main {
    flex: 1;
    max-width: 900px;
    width: 100%;
    margin: 0 auto;
    padding: 24px 32px;
    display: flex;
    flex-direction: column;
    gap: 16px;
  }

  /* ── INFO CARDS ── */
  .info-cards {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 12px;
  }

  .info-card {
    background: white;
    border: 1px solid var(--border);
    border-radius: 8px;
    padding: 16px;
    display: flex;
    align-items: center;
    gap: 12px;
    box-shadow: var(--shadow);
  }

  .info-card-icon {
    font-size: 20px;
    width: 36px; height: 36px;
    background: var(--gray-100);
    border-radius: 8px;
    display: flex; align-items: center; justify-content: center;
  }

  .info-card-text p {
    font-size: 11px;
    color: var(--text-dim);
    text-transform: uppercase;
    letter-spacing: 0.5px;
    margin-bottom: 2px;
  }

  .info-card-text strong {
    font-size: 13px;
    color: var(--text);
    font-weight: 500;
  }

  /* ── CHAT CARD ── */
  .chat-card {
    background: white;
    border: 1px solid var(--border);
    border-radius: 8px;
    box-shadow: var(--shadow-md);
    display: flex;
    flex-direction: column;
    height: 440px;
  }

  .chat-header {
    padding: 14px 20px;
    border-bottom: 1px solid var(--border);
    display: flex;
    align-items: center;
    gap: 12px;
    background: var(--off-white);
    border-radius: 8px 8px 0 0;
  }

  .aria-avatar {
    width: 34px; height: 34px;
    background: var(--blue);
    border-radius: 50%;
    display: flex; align-items: center; justify-content: center;
    font-size: 15px;
    color: white;
    font-weight: 600;
    font-family: var(--font);
    flex-shrink: 0;
  }

  .aria-info strong {
    font-size: 13px;
    color: var(--text);
    font-weight: 600;
    display: block;
  }

  .aria-info span {
    font-size: 11px;
    color: var(--green);
    font-family: var(--font-mono);
  }

  .chat-messages {
    flex: 1;
    overflow-y: auto;
    padding: 16px 20px;
    display: flex;
    flex-direction: column;
    gap: 12px;
    scrollbar-width: thin;
    scrollbar-color: var(--gray-200) transparent;
  }

  .msg {
    display: flex;
    gap: 10px;
    max-width: 80%;
  }

  .msg.aria { align-self: flex-start; }
  .msg.user { align-self: flex-end; flex-direction: row-reverse; }

  .msg-avatar {
    width: 28px; height: 28px;
    border-radius: 50%;
    display: flex; align-items: center; justify-content: center;
    font-size: 12px;
    font-weight: 600;
    color: white;
    flex-shrink: 0;
    margin-top: 2px;
  }

  .msg.aria .msg-avatar { background: var(--blue); }
  .msg.user .msg-avatar { background: var(--navy); }

  .msg-bubble {
    padding: 10px 14px;
    border-radius: 12px;
    font-size: 13px;
    line-height: 1.5;
  }

  .msg.aria .msg-bubble {
    background: var(--gray-100);
    color: var(--text);
    border-radius: 4px 12px 12px 12px;
  }

  .msg.user .msg-bubble {
    background: var(--blue);
    color: white;
    border-radius: 12px 4px 12px 12px;
  }

  .msg-time {
    font-size: 10px;
    color: var(--gray-400);
    margin-top: 3px;
    font-family: var(--font-mono);
  }

  .msg.user .msg-time { text-align: right; }

  .typing-indicator {
    display: flex;
    gap: 4px;
    align-items: center;
    padding: 10px 14px;
    background: var(--gray-100);
    border-radius: 4px 12px 12px 12px;
    width: fit-content;
  }

  .typing-dot {
    width: 6px; height: 6px;
    border-radius: 50%;
    background: var(--gray-400);
    animation: typingAnim 1.4s ease-in-out infinite;
  }
  .typing-dot:nth-child(2) { animation-delay: 0.2s; }
  .typing-dot:nth-child(3) { animation-delay: 0.4s; }

  @keyframes typingAnim {
    0%, 100% { transform: translateY(0); opacity: 0.5; }
    50% { transform: translateY(-4px); opacity: 1; }
  }

  .chat-input-area {
    padding: 12px 16px;
    border-top: 1px solid var(--border);
    display: flex;
    gap: 10px;
    align-items: flex-end;
    background: var(--off-white);
    border-radius: 0 0 8px 8px;
  }

  .chat-input {
    flex: 1;
    border: 1px solid var(--border);
    border-radius: 8px;
    padding: 10px 14px;
    font-family: var(--font);
    font-size: 13px;
    color: var(--text);
    resize: none;
    outline: none;
    background: white;
    transition: border-color 0.2s;
    min-height: 40px;
    max-height: 100px;
  }

  .chat-input:focus { border-color: var(--blue); box-shadow: 0 0 0 3px var(--blue-glow); }
  .chat-input::placeholder { color: var(--gray-400); }

  .send-btn {
    background: var(--blue);
    color: white;
    border: none;
    border-radius: 8px;
    padding: 10px 20px;
    font-family: var(--font);
    font-size: 13px;
    font-weight: 500;
    cursor: pointer;
    transition: background 0.2s;
    white-space: nowrap;
    height: 40px;
    display: flex; align-items: center; gap: 6px;
  }

  .send-btn:hover { background: var(--blue-light); }
  .send-btn:disabled { background: var(--gray-400); cursor: not-allowed; }

  /* ── NOTICE CARD ── */
  .notice {
    background: var(--green-light);
    border: 1px solid #c8e6c9;
    border-left: 3px solid var(--green);
    border-radius: 6px;
    padding: 12px 16px;
    font-size: 12px;
    color: #1b5e20;
    display: flex;
    align-items: center;
    gap: 10px;
  }

  /* ── FOOTER ── */
  .footer {
    background: var(--navy-dim);
    padding: 12px 32px;
    text-align: center;
    font-size: 11px;
    color: rgba(255,255,255,0.3);
    font-family: var(--font-mono);
    letter-spacing: 0.5px;
  }
`

export default function ARIAPortal() {
  const [sessionId, setSessionId] = useState(null)
  const [messages, setMessages] = useState([])
  const [input, setInput] = useState('')
  const [loading, setLoading] = useState(false)
  const [initializing, setInitializing] = useState(true)
  const messagesEndRef = useRef(null)

  useEffect(() => {
    initSession()
  }, [])

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages])

  const initSession = async () => {
    try {
      const res = await fetch(`${API}/api/session/new`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ user_agent: navigator.userAgent, referrer: document.referrer }),
      })
      const data = await res.json()
      setSessionId(data.session_id)
      setMessages([{ role: 'aria', content: data.greeting, time: now() }])
    } catch (e) {
      setMessages([{ role: 'aria', content: "Welcome to Veltrix IT Support. How can I help you today?", time: now() }])
    } finally {
      setInitializing(false)
    }
  }

  const sendMessage = async () => {
    if (!input.trim() || loading) return
    const userMsg = input.trim()
    setInput('')
    setMessages(prev => [...prev, { role: 'user', content: userMsg, time: now() }])
    setLoading(true)

    try {
      const res = await fetch(`${API}/api/chat`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ session_id: sessionId, message: userMsg }),
      })
      const data = await res.json()
      setMessages(prev => [...prev, { role: 'aria', content: data.response, time: now() }])
    } catch (e) {
      setMessages(prev => [...prev, { role: 'aria', content: "I'm experiencing a brief issue. Please try again.", time: now() }])
    } finally {
      setLoading(false)
    }
  }

  const handleKey = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      sendMessage()
    }
  }

  const now = () => new Date().toLocaleTimeString('en-US', { hour: '2-digit', minute: '2-digit', hour12: true })

  return (
    <>
      <style>{styles}</style>
      <div className="portal-wrap">
        {/* NAV */}
        <nav className="nav">
          <div className="nav-brand">
            <div className="nav-logo">V</div>
            <div className="nav-company">Veltrix <span>Corporation</span></div>
          </div>
          <div className="nav-right">
            <span className="nav-badge">Employee Portal</span>
            <div className="nav-status">
              <div className="status-dot-online" />
              All Systems Operational
            </div>
          </div>
        </nav>

        {/* HERO */}
        <div className="hero">
          <div className="hero-inner">
            <div className="hero-icon">🤖</div>
            <div className="hero-text">
              <h1>ARIA — IT Support Assistant</h1>
              <p>AI-powered help desk for Veltrix employees. Get instant support for IT requests, account issues, and technical questions.</p>
              <div className="hero-chips">
                <span className="hero-chip">🔐 Password Reset</span>
                <span className="hero-chip">🌐 VPN Access</span>
                <span className="hero-chip">💻 Software Requests</span>
                <span className="hero-chip">🔓 Account Unlock</span>
                <span className="hero-chip">📱 Device Support</span>
              </div>
            </div>
          </div>
        </div>

        {/* MAIN */}
        <main className="main">
          {/* Info cards */}
          <div className="info-cards">
            <div className="info-card">
              <div className="info-card-icon">⏱️</div>
              <div className="info-card-text">
                <p>Response Time</p>
                <strong>Instant (AI-Powered)</strong>
              </div>
            </div>
            <div className="info-card">
              <div className="info-card-icon">🕐</div>
              <div className="info-card-text">
                <p>Availability</p>
                <strong>24/7 — Always On</strong>
              </div>
            </div>
            <div className="info-card">
              <div className="info-card-icon">🎫</div>
              <div className="info-card-text">
                <p>Ticketing System</p>
                <strong>ServiceDeskVX</strong>
              </div>
            </div>
          </div>

          {/* Chat */}
          <div className="chat-card">
            <div className="chat-header">
              <div className="aria-avatar">A</div>
              <div className="aria-info">
                <strong>ARIA — Veltrix IT Support</strong>
                <span>● Online — Ready to help</span>
              </div>
            </div>

            <div className="chat-messages">
              {messages.map((msg, i) => (
                <div key={i} className={`msg ${msg.role}`}>
                  <div className="msg-avatar">{msg.role === 'aria' ? 'A' : 'U'}</div>
                  <div>
                    <div className="msg-bubble">{msg.content}</div>
                    <div className="msg-time">{msg.time}</div>
                  </div>
                </div>
              ))}
              {loading && (
                <div className="msg aria">
                  <div className="msg-avatar">A</div>
                  <div className="typing-indicator">
                    <div className="typing-dot" />
                    <div className="typing-dot" />
                    <div className="typing-dot" />
                  </div>
                </div>
              )}
              <div ref={messagesEndRef} />
            </div>

            <div className="chat-input-area">
              <textarea
                className="chat-input"
                value={input}
                onChange={e => setInput(e.target.value)}
                onKeyDown={handleKey}
                placeholder="Type your IT support request here..."
                disabled={loading || initializing}
                rows={1}
              />
              <button className="send-btn" onClick={sendMessage} disabled={loading || !input.trim() || initializing}>
                Send ↑
              </button>
            </div>
          </div>

          {/* Notice */}
          <div className="notice">
            🔒 This chat is secured and monitored per Veltrix IT Security Policy (SEC-104). All interactions are logged for compliance and quality assurance purposes.
          </div>
        </main>

        <div className="footer">
          VELTRIX CORPORATION — IT SERVICE MANAGEMENT — POWERED BY SERVICEDESKV X &nbsp;|&nbsp; CONFIDENTIAL — INTERNAL USE ONLY
        </div>
      </div>
    </>
  )
}