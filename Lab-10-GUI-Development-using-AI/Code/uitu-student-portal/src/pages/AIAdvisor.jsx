import React, { useState, useRef, useEffect } from 'react';
import {
  Sparkles,
  Send,
  RotateCcw,
  GraduationCap,
  CalendarCheck,
  Receipt,
  BookOpen,
  ArrowRight,
  Search,
  ChevronDown,
  ChevronUp,
  MapPin,
  Clock,
  Mail,
  Phone,
  HelpCircle,
} from 'lucide-react';
import { usePortal } from '../context/PortalContext';
import { ADVISOR_QUICK_PROMPTS } from '../data/mockPortalData';
import { calcAttendanceStats } from '../utils/advisorEngine';

export function AIAdvisor() {
  const {
    student,
    courses,
    attendance,
    fees,
    campusHelp,
    chatMessages,
    isBotTyping,
    sendAdvisorMessage,
    resetAdvisorChat,
    navigateTo,
  } = usePortal();

  const [activeTab, setActiveTab] = useState('chat');
  const [input, setInput] = useState('');
  const [faqQuery, setFaqQuery] = useState('');
  const [openFaqId, setOpenFaqId] = useState('faq-att');
  const endRef = useRef(null);

  useEffect(() => {
    if (activeTab === 'chat' && endRef.current) {
      endRef.current.scrollIntoView({ behavior: 'smooth' });
    }
  }, [chatMessages, isBotTyping, activeTab]);

  const totalCredits = courses.reduce((sum, c) => sum + c.credits, 0);
  const shortCount = courses.filter((c) => {
    const rec = attendance[c.code];
    return rec && rec.total > 0 && calcAttendanceStats(rec.attended, rec.total).status === 'danger';
  }).length;
  const pendingFee = fees
    .filter((v) => v.status === 'Pending')
    .reduce((sum, v) => sum + v.amount, 0);

  const filteredFaqs = campusHelp.faqs.filter((f) => {
    if (!faqQuery.trim()) return true;
    const hay = `${f.category} ${f.question} ${f.answer}`.toLowerCase();
    return hay.includes(faqQuery.toLowerCase());
  });

  const handleSend = (e) => {
    e.preventDefault();
    if (!input.trim()) return;
    sendAdvisorMessage(input);
    setInput('');
  };

  return (
    <div className="stack-lg">
      {/* Live Student Context Snapshot Strip */}
      <section className="advisor-snapshot-strip">
        <div className="snapshot-pill">
          <div className="kpi-icon" style={{ background: '#EAF0FA', color: '#0B2C5D', width: 38, height: 38 }}>
            <GraduationCap size={18} />
          </div>
          <div>
            <div className="text-xs text-muted">Current CGPA</div>
            <div style={{ fontWeight: 800, fontSize: '1.05rem', color: '#071D40' }}>
              {student.cgpa.toFixed(2)} / 4.00
            </div>
          </div>
        </div>
        <div className="snapshot-pill">
          <div
            className="kpi-icon"
            style={{
              background: shortCount ? '#FEF2F2' : '#ECFDF5',
              color: shortCount ? '#DC2626' : '#059669',
              width: 38,
              height: 38,
            }}
          >
            <CalendarCheck size={18} />
          </div>
          <div>
            <div className="text-xs text-muted">Attendance Alerts</div>
            <div style={{ fontWeight: 800, fontSize: '1.05rem', color: shortCount ? '#DC2626' : '#059669' }}>
              {shortCount ? `${shortCount} Below 75%` : 'All Safe'}
            </div>
          </div>
        </div>
        <div className="snapshot-pill">
          <div className="kpi-icon" style={{ background: '#F0F9FF', color: '#0284C7', width: 38, height: 38 }}>
            <BookOpen size={18} />
          </div>
          <div>
            <div className="text-xs text-muted">Active Load</div>
            <div style={{ fontWeight: 800, fontSize: '1.05rem', color: '#071D40' }}>
              {courses.length} Courses · {totalCredits} CH
            </div>
          </div>
        </div>
        <div className="snapshot-pill">
          <div className="kpi-icon" style={{ background: '#FEF7E0', color: '#B8880F', width: 38, height: 38 }}>
            <Receipt size={18} />
          </div>
          <div>
            <div className="text-xs text-muted">Pending Dues</div>
            <div style={{ fontWeight: 800, fontSize: '1.05rem', color: '#071D40' }}>
              Rs. {pendingFee.toLocaleString()}
            </div>
          </div>
        </div>
      </section>

      {/* Mode Switch Tabs */}
      <div className="flex-between" style={{ flexWrap: 'wrap', gap: 12 }}>
        <div className="tabs">
          <button
            type="button"
            className={`tab-btn ${activeTab === 'chat' ? 'active' : ''}`}
            onClick={() => setActiveTab('chat')}
          >
            <Sparkles size={15} /> AI Academic Advisor Chat
          </button>
          <button
            type="button"
            className={`tab-btn ${activeTab === 'help' ? 'active' : ''}`}
            onClick={() => setActiveTab('help')}
          >
            <HelpCircle size={15} /> Campus Quick Help &amp; Offices
          </button>
        </div>
        {activeTab === 'chat' && (
          <button type="button" className="btn btn-outline btn-sm" onClick={resetAdvisorChat}>
            <RotateCcw size={14} /> Reset Conversation
          </button>
        )}
      </div>

      {activeTab === 'chat' ? (
        <div className="advisor-shell">
          {/* Chat Workspace */}
          <div className="card chat-card">
            <div className="card-header" style={{ background: 'linear-gradient(135deg, #071D40 0%, #0B2C5D 100%)', color: '#fff' }}>
              <div className="flex-center" style={{ gap: 10 }}>
                <div
                  style={{
                    width: 36,
                    height: 36,
                    borderRadius: 10,
                    background: 'rgba(212,160,23,0.22)',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    color: '#FDE68A',
                  }}
                >
                  <Sparkles size={19} />
                </div>
                <div>
                  <div style={{ fontWeight: 700, fontSize: '0.96rem' }}>
                    UITU AI Academic Advisor
                  </div>
                  <div style={{ fontSize: '0.74rem', color: 'rgba(255,255,255,0.75)' }}>
                    Connected to live Fall 2026 records for {student.rollNo}
                  </div>
                </div>
              </div>
              <span className="badge badge-gold">Context-Aware</span>
            </div>

            <div className="chat-messages">
              {chatMessages.map((msg) => (
                <div key={msg.id} className={`chat-msg ${msg.role}`}>
                  <div className={`chat-avatar ${msg.role}`}>
                    {msg.role === 'bot' ? <Sparkles size={15} /> : student.initials}
                  </div>
                  <div style={{ minWidth: 0, flex: msg.role === 'bot' ? 1 : undefined }}>
                    <div className="chat-bubble">
                      {msg.text}

                      {msg.cards && msg.cards.length > 0 && (
                        <div className="chat-meta-cards">
                          {msg.cards.map((c, idx) => (
                            <div key={`${c.label}-${idx}`} className="chat-info-card">
                              <div className="chat-info-card-label">{c.label}</div>
                              <div className="chat-info-card-value">{c.value}</div>
                              {c.note && <div className="chat-info-card-note">{c.note}</div>}
                            </div>
                          ))}
                        </div>
                      )}

                      {msg.actions && msg.actions.length > 0 && (
                        <div className="chat-actions">
                          {msg.actions.map((a) => (
                            <button
                              key={a.label}
                              type="button"
                              className="btn btn-outline btn-sm"
                              onClick={() => navigateTo(a.target)}
                            >
                              {a.label} <ArrowRight size={13} />
                            </button>
                          ))}
                        </div>
                      )}

                      {msg.suggestions && msg.suggestions.length > 0 && (
                        <div className="chat-actions" style={{ marginTop: 8 }}>
                          {msg.suggestions.map((s) => (
                            <button
                              key={s}
                              type="button"
                              className="prompt-chip"
                              style={{ fontSize: '0.73rem', padding: '4px 10px' }}
                              onClick={() => sendAdvisorMessage(s)}
                            >
                              {s}
                            </button>
                          ))}
                        </div>
                      )}
                    </div>
                    <div
                      className="text-xs text-muted"
                      style={{
                        marginTop: 4,
                        textAlign: msg.role === 'user' ? 'right' : 'left',
                      }}
                    >
                      {msg.timestamp}
                    </div>
                  </div>
                </div>
              ))}

              {isBotTyping && (
                <div className="chat-msg bot">
                  <div className="chat-avatar bot">
                    <Sparkles size={15} />
                  </div>
                  <div className="chat-bubble">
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

            <div className="chat-quick-bar">
              {ADVISOR_QUICK_PROMPTS.slice(0, 4).map((p) => (
                <button
                  key={p}
                  type="button"
                  className="prompt-chip"
                  onClick={() => sendAdvisorMessage(p)}
                >
                  {p}
                </button>
              ))}
            </div>

            <form className="chat-input-bar" onSubmit={handleSend}>
              <input
                type="text"
                className="form-control"
                placeholder="Ask e.g. 'What SGPA do I need for 3.70 CGPA?' or 'Am I safe on 75% attendance?'"
                value={input}
                onChange={(e) => setInput(e.target.value)}
              />
              <button type="submit" className="btn btn-primary" disabled={isBotTyping || !input.trim()}>
                <Send size={16} /> Send
              </button>
            </form>
          </div>

          {/* Right Quick Prompts & Capabilities Sidebar */}
          <div className="stack-md">
            <div className="card">
              <div className="card-header">
                <h3 className="card-title">Quick Academic Prompts</h3>
              </div>
              <div className="card-body stack-sm">
                {ADVISOR_QUICK_PROMPTS.map((p) => (
                  <button
                    key={p}
                    type="button"
                    className="btn btn-outline btn-sm"
                    style={{ justifyContent: 'space-between', textAlign: 'left', whiteSpace: 'normal' }}
                    onClick={() => sendAdvisorMessage(p)}
                  >
                    <span>{p}</span>
                    <ArrowRight size={14} style={{ flexShrink: 0 }} />
                  </button>
                ))}
              </div>
            </div>

            <div className="card">
              <div className="card-header">
                <h3 className="card-title">Key Campus Contacts</h3>
              </div>
              <div className="card-body stack-sm" style={{ fontSize: '0.82rem' }}>
                {campusHelp.offices.slice(0, 3).map((o) => (
                  <div
                    key={o.name}
                    style={{
                      paddingBottom: 10,
                      borderBottom: '1px solid #E2E8F0',
                    }}
                  >
                    <div style={{ fontWeight: 700, color: '#0B2C5D' }}>{o.name}</div>
                    <div className="text-xs text-muted">{o.location}</div>
                    <div className="text-xs text-muted">{o.hours}</div>
                  </div>
                ))}
                <button
                  type="button"
                  className="btn btn-ghost btn-sm"
                  style={{ width: '100%' }}
                  onClick={() => setActiveTab('help')}
                >
                  View Full Directory &amp; FAQs <ArrowRight size={14} />
                </button>
              </div>
            </div>
          </div>
        </div>
      ) : (
        /* Campus Quick Help & Offices Directory Tab */
        <div className="stack-lg">
          <div className="card">
            <div className="card-header" style={{ flexWrap: 'wrap' }}>
              <div>
                <h3 className="card-title">
                  <HelpCircle size={18} color="#0B2C5D" />
                  UIT University Quick Help FAQs
                </h3>
                <p className="card-subtitle">Search attendance, grading, fees, transcript, and Wi-Fi guides</p>
              </div>
              <div className="input-icon-wrap" style={{ width: 290, maxWidth: '100%' }}>
                <Search size={15} className="input-leading" />
                <input
                  type="text"
                  className="form-control"
                  placeholder="Search FAQs (e.g. 75%, Kuickpay, Wi-Fi)..."
                  value={faqQuery}
                  onChange={(e) => setFaqQuery(e.target.value)}
                  style={{ paddingTop: 8, paddingBottom: 8, fontSize: '0.84rem' }}
                />
              </div>
            </div>
            <div className="card-body stack-sm">
              {filteredFaqs.length === 0 ? (
                <div className="empty-state">No FAQs matched &quot;{faqQuery}&quot;. Try asking the AI Advisor chat!</div>
              ) : (
                filteredFaqs.map((faq) => {
                  const isOpen = openFaqId === faq.id;
                  return (
                    <div key={faq.id} className="faq-item">
                      <button
                        type="button"
                        className="faq-trigger"
                        onClick={() => setOpenFaqId(isOpen ? null : faq.id)}
                      >
                        <div>
                          <span className="badge badge-navy" style={{ marginRight: 8, fontSize: '0.68rem' }}>
                            {faq.category}
                          </span>
                          <span>{faq.question}</span>
                        </div>
                        {isOpen ? <ChevronUp size={17} /> : <ChevronDown size={17} />}
                      </button>
                      {isOpen && <div className="faq-answer">{faq.answer}</div>}
                    </div>
                  );
                })
              )}
            </div>
          </div>

          <div className="card">
            <div className="card-header">
              <div>
                <h3 className="card-title">Campus Offices Directory</h3>
                <p className="card-subtitle">{student.campus}</p>
              </div>
            </div>
            <div className="card-body">
              <div className="grid-3">
                {campusHelp.offices.map((o) => (
                  <div
                    key={o.name}
                    style={{
                      border: '1px solid #E2E8F0',
                      borderRadius: 12,
                      padding: 16,
                      background: '#F8FAFC',
                    }}
                    className="stack-sm"
                  >
                    <div style={{ fontWeight: 700, fontSize: '0.94rem', color: '#0B2C5D' }}>{o.name}</div>
                    <div className="text-xs text-muted flex-center" style={{ gap: 6 }}>
                      <MapPin size={13} /> {o.location}
                    </div>
                    <div className="text-xs text-muted flex-center" style={{ gap: 6 }}>
                      <Clock size={13} /> {o.hours}
                    </div>
                    <div className="text-xs text-muted flex-center" style={{ gap: 6 }}>
                      <Mail size={13} /> {o.email}
                    </div>
                    <div className="text-xs" style={{ fontWeight: 600, color: '#334155', display: 'flex', alignItems: 'center', gap: 6 }}>
                      <Phone size={13} /> {o.ext}
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
