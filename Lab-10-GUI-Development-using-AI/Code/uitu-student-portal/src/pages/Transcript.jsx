import React, { useState } from 'react';
import { GraduationCap, Printer, TrendingUp, Sparkles } from 'lucide-react';
import { usePortal } from '../context/PortalContext';

function GpaTrendChart({ data }) {
  const width = 620;
  const height = 210;
  const padX = 48;
  const padY = 26;
  const minVal = 3.0;
  const maxVal = 4.0;

  const getX = (i) =>
    data.length <= 1 ? width / 2 : padX + (i * (width - padX * 2)) / (data.length - 1);
  const getY = (val) =>
    height - padY - ((val - minVal) / (maxVal - minVal)) * (height - padY * 2);

  const sgpaPoints = data.map((d, i) => `${getX(i)},${getY(d.sgpa)}`).join(' ');
  const cgpaPoints = data.map((d, i) => `${getX(i)},${getY(d.cgpa)}`).join(' ');
  const gridVals = [3.0, 3.25, 3.5, 3.75, 4.0];

  return (
    <div className="chart-box">
      <svg viewBox={`0 0 ${width} ${height}`} width="100%" height="210" role="img" aria-label="SGPA and CGPA progression chart">
        {gridVals.map((val) => {
          const y = getY(val);
          return (
            <g key={val}>
              <line x1={padX} y1={y} x2={width - padX} y2={y} stroke="#E2E8F0" strokeDasharray="4 4" />
              <text x={padX - 10} y={y + 4} textAnchor="end" fontSize="11" fill="#64748B">
                {val.toFixed(2)}
              </text>
            </g>
          );
        })}

        <polyline fill="none" stroke="#0B2C5D" strokeWidth="3" points={sgpaPoints} />
        <polyline fill="none" stroke="#D4A017" strokeWidth="3" strokeDasharray="6 4" points={cgpaPoints} />

        {data.map((d, i) => {
          const x = getX(i);
          return (
            <g key={d.semester}>
              <circle cx={x} cy={getY(d.sgpa)} r="5" fill="#0B2C5D" stroke="#FFFFFF" strokeWidth="2" />
              <text x={x} y={getY(d.sgpa) - 10} textAnchor="middle" fontSize="11" fontWeight="700" fill="#0B2C5D">
                {d.sgpa.toFixed(2)}
              </text>
              <circle cx={x} cy={getY(d.cgpa)} r="4.5" fill="#D4A017" stroke="#FFFFFF" strokeWidth="2" />
              <text x={x} y={height - 6} textAnchor="middle" fontSize="11" fontWeight="600" fill="#334155">
                {d.semester}
              </text>
            </g>
          );
        })}
      </svg>
      <div className="flex-center" style={{ justifyContent: 'center', gap: 20, marginTop: 4, fontSize: '0.78rem' }}>
        <span className="flex-center" style={{ gap: 6 }}>
          <span style={{ width: 14, height: 3, background: '#0B2C5D', display: 'inline-block' }} />
          Semester GPA (SGPA)
        </span>
        <span className="flex-center" style={{ gap: 6 }}>
          <span style={{ width: 14, height: 3, background: '#D4A017', display: 'inline-block' }} />
          Cumulative GPA (CGPA)
        </span>
      </div>
    </div>
  );
}

export function Transcript() {
  const { student, transcript, navigateTo, sendAdvisorMessage } = usePortal();
  const [filterSem, setFilterSem] = useState('ALL');

  const visibleTerms =
    filterSem === 'ALL' ? transcript : transcript.filter((t) => t.semester === filterSem);

  return (
    <div className="stack-lg">
      {/* Provisional Transcript Header */}
      <div className="card">
        <div className="card-body flex-between" style={{ flexWrap: 'wrap', gap: 16 }}>
          <div>
            <div className="flex-center" style={{ gap: 8, marginBottom: 4 }}>
              <span className="badge badge-navy">Provisional Academic Record</span>
              <span className="badge badge-success">Good Standing</span>
            </div>
            <h2 style={{ fontSize: '1.25rem' }} className="flex-center">
              <GraduationCap size={21} color="#0B2C5D" />
              {student.name} ({student.rollNo})
            </h2>
            <p className="text-sm text-muted" style={{ marginTop: 2 }}>
              {student.program} · Reg No: {student.registrationNo} · Batch {student.batch}
            </p>
          </div>
          <div className="flex-center no-print" style={{ gap: 10, flexWrap: 'wrap' }}>
            <button
              type="button"
              className="btn btn-outline btn-sm"
              onClick={() => {
                navigateTo('ai-advisor');
                sendAdvisorMessage('What SGPA do I need for 3.70 CGPA?');
              }}
            >
              <Sparkles size={14} color="#B8880F" />
              Target CGPA Calculator
            </button>
            <button type="button" className="btn btn-primary btn-sm" onClick={() => window.print()}>
              <Printer size={14} />
              Print Transcript
            </button>
          </div>
        </div>
      </div>

      {/* KPI Summary & Trend Chart */}
      <section className="grid-2" style={{ alignItems: 'stretch' }}>
        <div className="card">
          <div className="card-header">
            <h3 className="card-title">
              <TrendingUp size={18} color="#0B2C5D" />
              SGPA / CGPA Progression
            </h3>
          </div>
          <div className="card-body">
            <GpaTrendChart data={transcript} />
          </div>
        </div>

        <div className="grid-2" style={{ gap: 14 }}>
          <div className="kpi-card" style={{ flexDirection: 'column', justifyContent: 'center' }}>
            <div className="kpi-label">Cumulative GPA</div>
            <div className="kpi-value" style={{ fontSize: '2.1rem' }}>
              {student.cgpa.toFixed(2)}
            </div>
            <div className="kpi-sub">Out of 4.00 scale</div>
          </div>
          <div className="kpi-card" style={{ flexDirection: 'column', justifyContent: 'center' }}>
            <div className="kpi-label">Latest SGPA (Spring 2026)</div>
            <div className="kpi-value" style={{ fontSize: '2.1rem', color: '#059669' }}>
              {transcript[transcript.length - 1].sgpa.toFixed(2)}
            </div>
            <div className="kpi-sub">Dean&apos;s Honor List tier</div>
          </div>
          <div className="kpi-card" style={{ flexDirection: 'column', justifyContent: 'center' }}>
            <div className="kpi-label">Credits Completed</div>
            <div className="kpi-value" style={{ fontSize: '1.9rem' }}>
              {student.completedCredits}
            </div>
            <div className="kpi-sub">Of {student.totalDegreeCredits} degree credits</div>
          </div>
          <div className="kpi-card" style={{ flexDirection: 'column', justifyContent: 'center' }}>
            <div className="kpi-label">Remaining Credits</div>
            <div className="kpi-value" style={{ fontSize: '1.9rem', color: '#D97706' }}>
              {student.totalDegreeCredits - student.completedCredits}
            </div>
            <div className="kpi-sub">Including Fall 2026 load</div>
          </div>
        </div>
      </section>

      {/* Filter Bar */}
      <div className="flex-between no-print" style={{ flexWrap: 'wrap', gap: 10 }}>
        <h3 style={{ fontSize: '1rem' }}>Semester-Wise Course Grades</h3>
        <select
          className="semester-select"
          value={filterSem}
          onChange={(e) => setFilterSem(e.target.value)}
        >
          <option value="ALL">All Completed Semesters</option>
          {transcript.map((t) => (
            <option key={t.semester} value={t.semester}>
              {t.semester}
            </option>
          ))}
        </select>
      </div>

      {/* Semester Tables */}
      <div className="stack-md">
        {visibleTerms.map((term) => (
          <div key={term.semester} className="card">
            <div className="card-header" style={{ flexWrap: 'wrap' }}>
              <div>
                <h4 className="card-title">{term.semester}</h4>
                <p className="card-subtitle">{term.credits} Credit Hours Completed</p>
              </div>
              <div className="flex-center" style={{ gap: 8 }}>
                <span className="badge badge-navy">SGPA: {term.sgpa.toFixed(2)}</span>
                <span className="badge badge-gold">CGPA: {term.cgpa.toFixed(2)}</span>
              </div>
            </div>
            <div className="table-wrap">
              <table className="data-table">
                <thead>
                  <tr>
                    <th>Course Code</th>
                    <th>Course Title</th>
                    <th>Credits</th>
                    <th>Grade</th>
                    <th>Grade Points</th>
                  </tr>
                </thead>
                <tbody>
                  {term.courses.map((c) => (
                    <tr key={c.code}>
                      <td>
                        <span className="code-tag">{c.code}</span>
                      </td>
                      <td style={{ fontWeight: 600, color: '#0F172A' }}>{c.title}</td>
                      <td>{c.credits}</td>
                      <td>
                        <span
                          className={`badge ${
                            c.grade.startsWith('A') ? 'badge-success' : 'badge-info'
                          }`}
                        >
                          {c.grade}
                        </span>
                      </td>
                      <td style={{ fontWeight: 700 }}>{c.points.toFixed(2)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
