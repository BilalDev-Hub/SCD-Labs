import React, { useState } from 'react';
import { CalendarCheck, AlertTriangle, CheckCircle2, Sparkles, Info } from 'lucide-react';
import { usePortal } from '../context/PortalContext';
import { calcAttendanceStats } from '../utils/advisorEngine';

export function Attendance() {
  const { courses, attendance, navigateTo, sendAdvisorMessage } = usePortal();
  const [selectedCode, setSelectedCode] = useState(courses[4]?.code || courses[0]?.code);

  const selectedCourse = courses.find((c) => c.code === selectedCode) || courses[0];
  const selectedRec = attendance[selectedCourse?.code] || { attended: 0, total: 0, sessions: [] };
  const selectedStats = calcAttendanceStats(selectedRec.attended, selectedRec.total);

  const handleAskAdvisor = (code) => {
    navigateTo('ai-advisor');
    sendAdvisorMessage(`What is my attendance status for ${code}?`);
  };

  return (
    <div className="stack-lg">
      {/* Policy Banner */}
      <div className="alert-banner alert-info">
        <Info size={19} style={{ flexShrink: 0, marginTop: 2 }} />
        <div className="flex-between" style={{ flex: 1, flexWrap: 'wrap', gap: 10 }}>
          <span>
            <strong>UITU 75% Attendance Policy:</strong> Students must maintain at least{' '}
            <strong>75%</strong> attendance in every theory and lab course to remain eligible for
            Fall 2026 final examinations.
          </span>
          <button
            type="button"
            className="btn btn-outline btn-sm"
            onClick={() => handleAskAdvisor(selectedCourse.code)}
          >
            <Sparkles size={14} color="#B8880F" />
            Ask AI Advisor
          </button>
        </div>
      </div>

      {/* Course Selector Cards */}
      <section className="grid-3">
        {courses.map((course) => {
          const rec = attendance[course.code] || { attended: 0, total: 0, sessions: [] };
          const stats = calcAttendanceStats(rec.attended, rec.total);
          const color =
            stats.status === 'danger' ? '#DC2626' : stats.status === 'warning' ? '#D97706' : '#059669';
          const badgeCls =
            stats.status === 'danger'
              ? 'badge-danger'
              : stats.status === 'warning'
              ? 'badge-warning'
              : 'badge-success';

          return (
            <button
              key={course.code}
              type="button"
              className={`attendance-course-card ${selectedCode === course.code ? 'selected' : ''}`}
              onClick={() => setSelectedCode(course.code)}
            >
              <div className="flex-between" style={{ marginBottom: 8 }}>
                <span className="code-tag">{course.code}</span>
                <span className={`badge ${badgeCls}`}>
                  {stats.status === 'danger' ? 'Short (<75%)' : stats.status === 'warning' ? 'Watch' : 'Safe'}
                </span>
              </div>
              <div style={{ fontWeight: 700, fontSize: '0.92rem', color: '#0F172A', marginBottom: 8 }}>
                {course.title}
              </div>
              <div className="flex-between" style={{ marginBottom: 6 }}>
                <span style={{ fontSize: '1.3rem', fontWeight: 800, color }}>{stats.pct}%</span>
                <span className="text-xs text-muted">
                  {rec.attended} Present / {rec.total} Held
                </span>
              </div>
              <div className="progress-track" style={{ marginBottom: 8 }}>
                <div
                  className="progress-fill"
                  style={{ width: `${Math.min(100, stats.pct)}%`, background: color }}
                />
              </div>
              <div className="text-xs" style={{ color: stats.status === 'danger' ? '#B91C1C' : '#475569' }}>
                {rec.total === 0
                  ? 'No lectures conducted yet'
                  : stats.status === 'danger'
                  ? `Attend next ${stats.classesNeeded} consecutive class(es) to reach 75%`
                  : `Safe margin: up to ${stats.safeAbsences} absence(s)`}
              </div>
            </button>
          );
        })}
      </section>

      {/* Selected Course Session-by-Session Log */}
      <div className="card">
        <div className="card-header" style={{ flexWrap: 'wrap' }}>
          <div>
            <h3 className="card-title">
              <CalendarCheck size={18} color="#0B2C5D" />
              Session-by-Session Log — {selectedCourse.code}: {selectedCourse.title}
            </h3>
            <p className="card-subtitle">
              Instructor: {selectedCourse.faculty} · {selectedCourse.schedule}
            </p>
          </div>
          <div className="flex-center" style={{ gap: 8, flexWrap: 'wrap' }}>
            {selectedStats.status === 'danger' ? (
              <span className="badge badge-danger">
                <AlertTriangle size={13} /> Needs {selectedStats.classesNeeded} consecutive classes
              </span>
            ) : (
              <span className="badge badge-success">
                <CheckCircle2 size={13} /> Eligible ({selectedStats.safeAbsences} safe absences)
              </span>
            )}
            <button
              type="button"
              className="btn btn-outline btn-sm"
              onClick={() => navigateTo('support')}
            >
              Report Discrepancy (S3)
            </button>
          </div>
        </div>

        <div className="table-wrap">
          {selectedRec.sessions.length === 0 ? (
            <div className="empty-state">No attendance sessions recorded for this course yet.</div>
          ) : (
            <table className="data-table">
              <thead>
                <tr>
                  <th>Session #</th>
                  <th>Date</th>
                  <th>Lecture / Topic</th>
                  <th>Status</th>
                </tr>
              </thead>
              <tbody>
                {selectedRec.sessions.map((s) => (
                  <tr key={s.session}>
                    <td style={{ fontWeight: 700 }}>#{s.session}</td>
                    <td>{s.date}</td>
                    <td>{s.topic}</td>
                    <td>
                      <span
                        className={`badge ${
                          s.status === 'Present' ? 'badge-success' : 'badge-danger'
                        }`}
                      >
                        {s.status}
                      </span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </div>
      </div>
    </div>
  );
}
