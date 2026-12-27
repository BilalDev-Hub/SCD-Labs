import React, { useState } from 'react';
import {
  User,
  Lock,
  Eye,
  EyeOff,
  Sparkles,
  BookOpen,
  CalendarCheck,
  Receipt,
  LifeBuoy,
  ShieldCheck,
  ArrowRight,
  X,
} from 'lucide-react';
import { UituLogo } from './UituLogo';
import { usePortal } from '../context/PortalContext';

export function LoginPage() {
  const { login, student } = usePortal();
  const [rollNo, setRollNo] = useState(student.rollNo);
  const [password, setPassword] = useState('••••••••••••');
  const [showPass, setShowPass] = useState(false);
  const [showForgotModal, setShowForgotModal] = useState(false);
  const [error, setError] = useState('');

  const handleSubmit = (e) => {
    e.preventDefault();
    if (!rollNo.trim()) {
      setError('Please enter your UITU Registration / Roll Number.');
      return;
    }
    setError('');
    login(rollNo);
  };

  return (
    <div className="login-shell">
      {/* Left Institutional Hero */}
      <section className="login-hero">
        <UituLogo light subtitle="eDU SMARTZ · Campus Management System" />

        <div className="login-hero-content" style={{ margin: '40px 0' }}>
          <div className="login-hero-pill">
            <Sparkles size={14} />
            Fall 2026 · Enhanced with AI Academic Advisor
          </div>
          <h1>Your complete UIT University digital campus in one place.</h1>
          <p className="login-hero-sub">
            Access course registrations, real-time attendance tracking, provisional transcripts, fee
            challans, S3 student support, and our new intelligent Academic Advisor Chatbot.
          </p>

          <div className="login-feature-list">
            <div className="login-feature-item">
              <div className="login-feature-icon">
                <CalendarCheck size={17} />
              </div>
              <div>
                <h4>75% Attendance Guard</h4>
                <p>Live lecture logs &amp; exam eligibility alerts</p>
              </div>
            </div>
            <div className="login-feature-item">
              <div className="login-feature-icon">
                <Sparkles size={17} />
              </div>
              <div>
                <h4>AI Academic Advisor</h4>
                <p>CGPA target math &amp; campus quick help</p>
              </div>
            </div>
            <div className="login-feature-item">
              <div className="login-feature-icon">
                <Receipt size={17} />
              </div>
              <div>
                <h4>Fee Ledger &amp; Challans</h4>
                <p>Printable vouchers with 1Link / Kuickpay ID</p>
              </div>
            </div>
            <div className="login-feature-item">
              <div className="login-feature-icon">
                <LifeBuoy size={17} />
              </div>
              <div>
                <h4>S3 Student Support</h4>
                <p>Track tickets with Registrar &amp; IT Cell</p>
              </div>
            </div>
          </div>
        </div>

        <div className="login-hero-footer">
          <span>ST-13, Block 7, Gulshan-e-Iqbal, Karachi · uitu.edu.pk</span>
          <span>CSE-301 Software Construction &amp; Development · Lab 10</span>
        </div>
      </section>

      {/* Right Sign-In Form */}
      <section className="login-panel">
        <div className="login-card">
          <div style={{ marginBottom: 22 }}>
            <span className="badge badge-navy" style={{ marginBottom: 10 }}>
              <ShieldCheck size={13} />
              eDU-Board Secure Login
            </span>
            <h2>Student Portal Sign In</h2>
            <p className="login-card-sub">
              Use your assigned UITU Roll / Registration Number and portal password.
            </p>
          </div>

          {error && (
            <div className="alert-banner alert-danger" style={{ marginBottom: 16, padding: '10px 12px' }}>
              <span className="text-sm">{error}</span>
            </div>
          )}

          <form onSubmit={handleSubmit}>
            <div className="form-group">
              <label className="form-label" htmlFor="rollNo">
                Registration / Roll Number
              </label>
              <div className="input-icon-wrap">
                <User size={16} className="input-leading" />
                <input
                  id="rollNo"
                  type="text"
                  className="form-control"
                  placeholder="e.g. 24SP-010-SE"
                  value={rollNo}
                  onChange={(e) => setRollNo(e.target.value)}
                />
              </div>
            </div>

            <div className="form-group">
              <div className="flex-between" style={{ marginBottom: 6 }}>
                <label className="form-label" htmlFor="password" style={{ marginBottom: 0 }}>
                  Portal Password
                </label>
                <button
                  type="button"
                  onClick={() => setShowForgotModal(true)}
                  style={{
                    background: 'none',
                    border: 'none',
                    color: '#164488',
                    fontSize: '0.78rem',
                    fontWeight: 600,
                    padding: 0,
                  }}
                >
                  Forgot password?
                </button>
              </div>
              <div className="input-icon-wrap">
                <Lock size={16} className="input-leading" />
                <input
                  id="password"
                  type={showPass ? 'text' : 'password'}
                  className="form-control"
                  placeholder="Enter domain password"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                />
                <button
                  type="button"
                  className="input-trailing"
                  onClick={() => setShowPass((p) => !p)}
                  aria-label="Toggle password visibility"
                >
                  {showPass ? <EyeOff size={16} /> : <Eye size={16} />}
                </button>
              </div>
            </div>

            <button type="submit" className="btn btn-primary btn-block" style={{ marginTop: 8, padding: '11px 16px' }}>
              Sign In to Portal
              <ArrowRight size={16} />
            </button>
          </form>

          <div className="login-divider">or preview instantly</div>

          <button
            type="button"
            className="btn btn-gold btn-block"
            onClick={() => login(student.rollNo)}
          >
            <BookOpen size={16} />
            Sign In as Demo Student ({student.rollNo})
          </button>

          <div className="login-quick-links">
            <button type="button" onClick={() => setShowForgotModal(true)}>
              S3 Support
            </button>
            <span>•</span>
            <button type="button" onClick={() => setShowForgotModal(true)}>
              UITU WebMail
            </button>
            <span>•</span>
            <button type="button" onClick={() => setShowForgotModal(true)}>
              Academic Calendar
            </button>
          </div>
        </div>
        <p className="text-xs text-muted" style={{ marginTop: 18, textAlign: 'center', maxWidth: 420 }}>
          Note: This is an interactive academic GUI prototype created for CSE-301 Lab 10 using sample
          Fall 2026 student records.
        </p>
      </section>

      {showForgotModal && (
        <div className="modal-backdrop" onClick={() => setShowForgotModal(false)}>
          <div className="modal-card" onClick={(e) => e.stopPropagation()} style={{ maxWidth: 460 }}>
            <div className="modal-header">
              <h3>UITU Portal Assistance</h3>
              <button
                type="button"
                className="btn-ghost"
                onClick={() => setShowForgotModal(false)}
                aria-label="Close"
              >
                <X size={18} />
              </button>
            </div>
            <div className="modal-body stack-md">
              <p className="text-sm text-muted">
                For official eDU-Board, S3 Support (<strong>s3.uitu.edu.pk</strong>), or UITU WebMail password
                resets, please contact the IT Support Helpdesk:
              </p>
              <div
                style={{
                  background: '#F8FAFC',
                  border: '1px solid #E2E8F0',
                  borderRadius: 10,
                  padding: 14,
                  fontSize: '0.84rem',
                }}
              >
                <div>
                  <strong>Location:</strong> Block A, Ground Floor, IT Cell
                </div>
                <div>
                  <strong>Hours:</strong> Mon–Fri, 08:30 AM – 05:00 PM
                </div>
                <div>
                  <strong>Email:</strong> ithelpdesk@uitu.edu.pk (Ext. 130)
                </div>
              </div>
              <p className="text-xs text-muted">
                To explore this prototype right away, simply click{' '}
                <strong>Sign In as Demo Student</strong> on the login screen.
              </p>
            </div>
            <div className="modal-footer">
              <button type="button" className="btn btn-primary" onClick={() => setShowForgotModal(false)}>
                Got it
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
