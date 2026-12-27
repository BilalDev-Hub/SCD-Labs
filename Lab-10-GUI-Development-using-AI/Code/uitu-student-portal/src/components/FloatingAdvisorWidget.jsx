import React, { useState, useRef, useEffect } from 'react';
import { Sparkles, X, Send, Maximize2, ArrowRight } from 'lucide-react';
import { usePortal } from '../context/PortalContext';

export function FloatingAdvisorWidget() {
  const {
    student,
    activePage,
    isWidgetOpen,
    toggleWidget,
    chatMessages,
    isBotTyping,
    sendAdvisorMessage,
    navigateTo,
  } = usePortal();

  const [input, setInput] = useState('');
  const endRef = useRef(null);

  useEffect(() => {
    if (isWidgetOpen && endRef.current) {
      endRef.current.scrollIntoView({ behavior: 'smooth' });
    }
  }, [chatMessages, isBotTyping, isWidgetOpen]);

  // Hide floating widget on the dedicated full-page AI Advisor hub
  if (activePage === 'ai-advisor') return null;

  const handleSend = (e) => {
    e.preventDefault();
    if (!input.trim()) return;
    sendAdvisorMessage(input);
    setInput('');
  };

  if (!isWidgetOpen) {
    return (
      <button
        type="button"
        className="fab-advisor"
        onClick={() => toggleWidget(true)}
        aria-label="Open UITU AI Academic Advisor"
      >
        <Sparkles size={18} color="#FDE68A" />
        <span>AI Advisor</span>
      </button>
    );
  }

  return (
    <div className="floating-drawer" role="dialog" aria-label="UITU AI Academic Advisor Chat">
      <div className="floating-drawer-head">
        <div className="flex-center" style={{ gap: 9 }}>
          <div
            style={{
              width: 32,
              height: 32,
              borderRadius: 9,
              background: 'rgba(212,160,23,0.22)',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              color: '#FDE68A',
            }}
          >
            <Sparkles size={17} />
          </div>
          <div style={{ lineHeight: 1.2 }}>
            <div style={{ fontWeight: 700, fontSize: '0.9rem' }}>UITU AI Advisor</div>
            <div style={{ fontSize: '0.7rem', color: 'rgba(255,255,255,0.75)' }}>
              Live portal context · Quick help
            </div>
          </div>
        </div>
        <div className="flex-center" style={{ gap: 4 }}>
          <button
            type="button"
            onClick={() => {
              toggleWidget(false);
              navigateTo('ai-advisor');
            }}
            title="Expand full AI Advisor hub"
            style={{
              background: 'rgba(255,255,255,0.12)',
              border: 'none',
              color: '#fff',
              width: 30,
              height: 30,
              borderRadius: 7,
              display: 'inline-flex',
              alignItems: 'center',
              justifyContent: 'center',
            }}
          >
            <Maximize2 size={14} />
          </button>
          <button
            type="button"
            onClick={() => toggleWidget(false)}
            title="Close chat"
            style={{
              background: 'rgba(255,255,255,0.12)',
              border: 'none',
              color: '#fff',
              width: 30,
              height: 30,
              borderRadius: 7,
              display: 'inline-flex',
              alignItems: 'center',
              justifyContent: 'center',
            }}
          >
            <X size={16} />
          </button>
        </div>
      </div>

      <div className="chat-messages" style={{ padding: 12 }}>
        {chatMessages.map((msg) => (
          <div key={msg.id} className={`chat-msg ${msg.role}`} style={{ maxWidth: '94%' }}>
            <div className={`chat-avatar ${msg.role}`} style={{ width: 28, height: 28, fontSize: '0.68rem' }}>
              {msg.role === 'bot' ? <Sparkles size={14} /> : student.initials}
            </div>
            <div style={{ minWidth: 0 }}>
              <div className="chat-bubble" style={{ fontSize: '0.82rem', padding: '9px 12px' }}>
                {msg.text}
                {msg.actions && msg.actions.length > 0 && (
                  <div className="chat-actions">
                    {msg.actions.map((act) => (
                      <button
                        key={act.label}
                        type="button"
                        className="btn btn-outline btn-sm"
                        style={{ fontSize: '0.72rem', padding: '4px 9px' }}
                        onClick={() => {
                          toggleWidget(false);
                          navigateTo(act.target);
                        }}
                      >
                        {act.label} <ArrowRight size={12} />
                      </button>
                    ))}
                  </div>
                )}
              </div>
            </div>
          </div>
        ))}

        {isBotTyping && (
          <div className="chat-msg bot">
            <div className="chat-avatar bot" style={{ width: 28, height: 28 }}>
              <Sparkles size={14} />
            </div>
            <div className="chat-bubble" style={{ padding: '8px 12px' }}>
              <div className="typing-dots">
                <span />
                <span />
                <span />
              </div>
            </div>
          </div>
        )}
        <div ref={endRef} />
      </div>

      <div className="chat-quick-bar" style={{ padding: '8px 10px' }}>
        {['Am I safe on 75% attendance?', '3.70 CGPA target?'].map((q) => (
          <button
            key={q}
            type="button"
            className="prompt-chip"
            style={{ fontSize: '0.71rem', padding: '4px 9px' }}
            onClick={() => sendAdvisorMessage(q)}
          >
            {q}
          </button>
        ))}
      </div>

      <form className="chat-input-bar" onSubmit={handleSend} style={{ padding: '10px 12px' }}>
        <input
          type="text"
          className="form-control"
          placeholder="Ask about attendance, GPA, fees..."
          value={input}
          onChange={(e) => setInput(e.target.value)}
          style={{ padding: '8px 11px', fontSize: '0.84rem' }}
        />
        <button type="submit" className="btn btn-primary" style={{ padding: '8px 12px' }} aria-label="Send">
          <Send size={15} />
        </button>
      </form>
    </div>
  );
}
