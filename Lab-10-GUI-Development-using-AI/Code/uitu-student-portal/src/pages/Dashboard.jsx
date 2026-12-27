import React from 'react';
import {
  GraduationCap,
  CalendarCheck,
  Receipt,
  BookOpen,
  Clock,
  Sparkles,
  AlertTriangle,
  ArrowRight,
  Megaphone,
  MapPin,
} from 'lucide-react';
import { usePortal } from '../context/PortalContext';
import { calcAttendanceStats } from '../utils/advisorEngine';

export function Dashboard() {
  const {
    student,
    courses,
    attendance,
    timetable,
    fees,
    announcements,
    navigateTo,
    sendAdvisorMessage,
  } = usePortal();

  const totalCredits = courses.reduce((sum, c) => sum + c.credits, 0);
  const attendanceStats = courses
    .map((c) => {
      const rec = attendance[c.code];
      if (!rec || rec.total === 0) return null;
      return { course: c, rec, ...calcAttendanceStats(rec.attended, rec.total) };
    })
    .filter(Boolean);

  const avgAttendance = attendanceStats.length
    ? (
        attendanceStats.reduce((sum, s) => sum + s.pct, 0) / attendanceStats.length
      ).toFixed(1)
    : '100.0';

  const shortCourses = attendanceStats.filter((s) => s.status === 'danger');
  const pendingFee = fees
    .filter((v) => v.status === 'Pending')
    .reduce((sum, v) => sum + v.amount, 0);

  const dayNames = ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'];
  const realDay = dayNames[new Date().getDay()];
  const scheduleDay = timetable[realDay] ? realDay : 'Monday';
  const todayClasses = timetable[scheduleDay] || [];

  const handleQuickAsk = (prompt) => {
    navigateTo('ai-advisor');
    sendAdvisorMessage(prompt);
  };

  return (
    <div className="stack-lg">
      {/* Welcome Banner */}
      <section className="welcome-banner">
        <div style={{ position: 'relative', zIndex: 1 }}>
          <h2>Welcome back, {student.name}!</h2>
          <p>
            {student.program} · Section {student.section} · Advisor: {student.advisor}
          </p>
          <div className="welcome-meta">
            <span className="welcome-chip">Roll No: {student.rollNo}</span>
            <span className="welcome-chip">{student.currentTerm}</span>
            <span className="welcome-chip">{student.academicStanding}</span>
          </div>
        </div>
        <div className="welcome-actions">
          <button
            type="button"
            className="btn btn-gold"
            onClick={() => navigateTo('ai-advisor')}
          >
            <Sparkles size={16} />
            Open AI Academic Advisor
          </button>
          <button
            type="button"
            className="btn"
            style={{ background: 'rgba(255,255,255,0.14)', color: '#fff', border: '1px solid rgba(255,255,255,0.24)' }}
            onClick={() => navigateTo('fees')}
          >
            <Receipt size={16} />
            View Fee Challan
          </button>
        </div>
      </section>

      {/* Short Attendance Alert Banner */}
      {shortCourses.length > 0 && (
        <div className="alert-banner alert-danger">
          <AlertTriangle size={20} style={{ flexShrink: 0, marginTop: 2 }} />
          <div className="flex-between" style={{ flex: 1, flexWrap: 'wrap', gap: 12 }}>
            <div>
              <strong>Action Required — Short Attendance Alert:</strong>{' '}
              {shortCourses.map((s) => `${s.course.code} (${s.pct}%)`).join(', ')} is below UITU&apos;s
              75% exam eligibility threshold. Attend the next{' '}
              <strong>{shortCourses[0].classesNeeded} consecutive class(es)</strong> to recover.
            </div>
            <button
              type="button"
              className="btn btn-danger-outline btn-sm"
              onClick={() => navigateTo('attendance')}
            >
              Inspect Attendance
            </button>
          </div>
        </div>
      )}

      {/* 4 KPI Cards */}
      <section className="grid-4">
        <div className="kpi-card">
          <div>
            <div className="kpi-label">Cumulative GPA</div>
            <div className="kpi-value">{student.cgpa.toFixed(2)}</div>
            <div className="kpi-sub">
              {student.completedCredits} / {student.totalDegreeCredits} credits earned
            </div>
          </div>
          <div className="kpi-icon" style={{ background: '#EAF0FA', color: '#0B2C5D' }}>
            <GraduationCap size={22} />
          </div>
        </div>

        <div className="kpi-card">
          <div>
            <div className="kpi-label">Average Attendance</div>
            <div className="kpi-value">{avgAttendance}%</div>
            <div className="kpi-sub" style={{ color: shortCourses.length ? '#DC2626' : '#059669' }}>
              {shortCourses.length
                ? `${shortCourses.length} course below 75%`
                : 'All courses exam eligible'}
            </div>
          </div>
          <div
            className="kpi-icon"
            style={{
              background: shortCourses.length ? '#FEF2F2' : '#ECFDF5',
              color: shortCourses.length ? '#DC2626' : '#059669',
            }}
          >
            <CalendarCheck size={22} />
          </div>
        </div>

        <div className="kpi-card">
          <div>
            <div className="kpi-label">Registered Courses</div>
            <div className="kpi-value">{courses.length}</div>
            <div className="kpi-sub">{totalCredits} / 18 credit hours active</div>
          </div>
          <div className="kpi-icon" style={{ background: '#F0F9FF', color: '#0284C7' }}>
            <BookOpen size={22} />
          </div>
        </div>

        <div className="kpi-card">
          <div>
            <div className="kpi-label">Pending Fee Dues</div>
            <div className="kpi-value">Rs. {pendingFee.toLocaleString()}</div>
            <div className="kpi-sub">
              {pendingFee > 0 ? 'Due Jan 10, 2027 (HBL / 1Link)' : 'No outstanding balance'}
            </div>
          </div>
          <div className="kpi-icon" style={{ background: '#FEF7E0', color: '#B8880F' }}>
            <Receipt size={22} />
          </div>
        </div>
      </section>

      {/* Main 2-Column Workspace */}
      <section className="grid-2" style={{ alignItems: 'start' }}>
        {/* Left: Today's Schedule + AI Advisor Promo */}
        <div className="stack-lg">
          <div className="card">
            <div className="card-header">
              <div>
                <h3 className="card-title">
                  <Clock size={18} color="#0B2C5D" />
                  {timetable[realDay] ? `Today's Classes (${realDay})` : `Upcoming Classes (${scheduleDay})`}
                </h3>
                <p className="card-subtitle">Your active Fall 2026 schedule snapshot</p>
              </div>
              <button type="button" className="btn btn-outline btn-sm" onClick={() => navigateTo('timetable')}>
                Full Week
              </button>
            </div>
            <div className="card-body stack-sm">
              {todayClasses.map((slot) => (
                <div
                  key={`${slot.code}-${slot.time}`}
                  style={{
                    display: 'flex',
                    justifyContent: 'space-between',
                    alignItems: 'center',
                    gap: 12,
                    padding: '12px 14px',
                    borderRadius: 10,
                    border: '1px solid #E2E8F0',
                    borderLeft: `4px solid ${slot.type === 'Lab' ? '#D4A017' : '#0B2C5D'}`,
                    background: '#F8FAFC',
                  }}
                >
                  <div>
                    <div className="flex-center" style={{ gap: 8, marginBottom: 3 }}>
                      <span className="code-tag">{slot.code}</span>
                      <span style={{ fontWeight: 700, fontSize: '0.88rem' }}>{slot.title}</span>
                    </div>
                    <div className="text-xs text-muted flex-center" style={{ gap: 10, flexWrap: 'wrap' }}>
                      <span>{slot.time}</span>
                      <span className="flex-center" style={{ gap: 3 }}>
                        <MapPin size={12} /> {slot.room}
                      </span>
                      <span>{slot.faculty}</span>
                    </div>
                  </div>
                  <span className={`badge ${slot.type === 'Lab' ? 'badge-gold' : 'badge-navy'}`}>
                    {slot.type}
                  </span>
                </div>
              ))}
            </div>
          </div>

          {/* Featured AI Academic Advisor Card */}
          <div className="ai-promo-card">
            <div className="flex-between" style={{ alignItems: 'flex-start' }}>
              <div>
                <span className="badge badge-gold" style={{ marginBottom: 8 }}>
                  <Sparkles size={12} /> Added Feature · Lab 10
                </span>
                <h3 style={{ fontSize: '1.08rem', color: '#071D40' }}>
                  UITU AI Academic Advisor &amp; Quick Help
                </h3>
                <p className="text-sm" style={{ color: '#475569', marginTop: 4 }}>
                  Ask live questions about your 75% attendance safety margin, target CGPA math,
                  fee challan details, or campus office timings.
                </p>
              </div>
            </div>
            <div className="ai-promo-chips">
              {[
                'Am I safe on 75% attendance?',
                'What SGPA do I need for 3.70 CGPA?',
                'Do I have any pending fee challan?',
              ].map((prompt) => (
                <button
                  key={prompt}
                  type="button"
                  className="prompt-chip"
                  onClick={() => handleQuickAsk(prompt)}
                >
                  {prompt}
                </button>
              ))}
            </div>
            <div>
              <button type="button" className="btn btn-primary btn-sm" onClick={() => navigateTo('ai-advisor')}>
                Launch Full AI Advisor Hub <ArrowRight size={14} />
              </button>
            </div>
          </div>
        </div>

        {/* Right: Course Attendance + Announcements */}
        <div className="stack-lg">
          <div className="card">
            <div className="card-header">
              <div>
                <h3 className="card-title">
                  <CalendarCheck size={18} color="#0B2C5D" />
                  Course Attendance Overview
                </h3>
                <p className="card-subtitle">Minimum 75% required per course</p>
              </div>
              <button type="button" className="btn btn-outline btn-sm" onClick={() => navigateTo('attendance')}>
                Details
              </button>
            </div>
            <div className="card-body stack-md">
              {attendanceStats.map(({ course, rec, pct, status }) => {
                const barColor =
                  status === 'danger' ? '#DC2626' : status === 'warning' ? '#D97706' : '#059669';
                const badgeClass =
                  status === 'danger'
                    ? 'badge-danger'
                    : status === 'warning'
                    ? 'badge-warning'
                    : 'badge-success';
                return (
                  <div key={course.code}>
                    <div className="flex-between" style={{ marginBottom: 6 }}>
                      <div style={{ minWidth: 0 }}>
                        <span style={{ fontWeight: 700, fontSize: '0.86rem' }}>{course.code}</span>{' '}
                        <span className="text-xs text-muted">{course.title}</span>
                      </div>
                      <span className={`badge ${badgeClass}`}>
                        {pct}% ({rec.attended}/{rec.total})
                      </span>
                    </div>
                    <div className="progress-track">
                      <div
                        className="progress-fill"
                        style={{ width: `${Math.min(100, pct)}%`, background: barColor }}
                      />
                    </div>
                  </div>
                );
              })}
            </div>
          </div>

          <div className="card">
            <div className="card-header">
              <div>
                <h3 className="card-title">
                  <Megaphone size={18} color="#0B2C5D" />
                  University Noticeboard
                </h3>
                <p className="card-subtitle">Latest updates from UITU departments</p>
              </div>
            </div>
            <div className="card-body stack-md">
              {announcements.map((item) => (
                <div
                  key={item.id}
                  style={{
                    paddingBottom: 14,
                    borderBottom: '1px solid #E2E8F0',
                  }}
                >
                  <div className="flex-between" style={{ marginBottom: 4 }}>
                    <span className="badge badge-info">{item.tag}</span>
                    <span className="text-xs text-muted">{item.date}</span>
                  </div>
                  <div style={{ fontWeight: 700, fontSize: '0.9rem', marginTop: 4 }}>{item.title}</div>
                  <div className="text-xs text-muted" style={{ marginTop: 3 }}>
                    {item.body}
                  </div>
                  <div className="text-xs" style={{ marginTop: 4, color: '#0B2C5D', fontWeight: 600 }}>
                    {item.source}
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      </section>
    </div>
  );
}
