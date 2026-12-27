import React, { useState } from 'react';
import { BookOpen, PlusCircle, Trash2, Info, X, CheckCircle2, AlertCircle } from 'lucide-react';
import { usePortal } from '../context/PortalContext';

export function Courses() {
  const { courses, availableElectives, registerCourse, dropCourse, student } = usePortal();
  const [tab, setTab] = useState('registered');
  const [selectedCourse, setSelectedCourse] = useState(null);
  const [toast, setToast] = useState(null);

  const totalCredits = courses.reduce((sum, c) => sum + c.credits, 0);

  const showToast = (ok, message) => {
    setToast({ ok, message });
    window.setTimeout(() => setToast(null), 3500);
  };

  const handleAdd = (course) => {
    const res = registerCourse(course);
    showToast(res.ok, res.message);
  };

  const handleDrop = (code) => {
    const res = dropCourse(code);
    showToast(res.ok, res.message);
  };

  return (
    <div className="stack-lg">
      {toast && (
        <div className={`alert-banner ${toast.ok ? 'alert-success' : 'alert-danger'}`}>
          {toast.ok ? <CheckCircle2 size={18} /> : <AlertCircle size={18} />}
          <span>{toast.message}</span>
        </div>
      )}

      {/* Header Row */}
      <div className="card">
        <div className="card-body flex-between" style={{ flexWrap: 'wrap', gap: 16 }}>
          <div>
            <h2 style={{ fontSize: '1.2rem' }}>{student.currentTerm} Course Load</h2>
            <p className="text-sm text-muted" style={{ marginTop: 3 }}>
              Enrolled in <strong>{courses.length} courses</strong> ·{' '}
              <strong>{totalCredits} / 18</strong> credit hours utilized ({18 - totalCredits} CH
              remaining).
            </p>
          </div>
          <div className="tabs">
            <button
              type="button"
              className={`tab-btn ${tab === 'registered' ? 'active' : ''}`}
              onClick={() => setTab('registered')}
            >
              <BookOpen size={15} /> Registered ({courses.length})
            </button>
            <button
              type="button"
              className={`tab-btn ${tab === 'adddrop' ? 'active' : ''}`}
              onClick={() => setTab('adddrop')}
            >
              <PlusCircle size={15} /> Add / Drop Electives ({availableElectives.length})
            </button>
          </div>
        </div>
      </div>

      {tab === 'registered' ? (
        <div className="card">
          <div className="card-header">
            <div>
              <h3 className="card-title">Registered Courses</h3>
              <p className="card-subtitle">Click details on any course for syllabus and prerequisites</p>
            </div>
            <span className="badge badge-navy">{totalCredits} Credit Hours</span>
          </div>
          <div className="table-wrap">
            <table className="data-table">
              <thead>
                <tr>
                  <th>Code</th>
                  <th>Course Title</th>
                  <th>Type</th>
                  <th>CH</th>
                  <th>Faculty</th>
                  <th>Schedule &amp; Venue</th>
                  <th>Actions</th>
                </tr>
              </thead>
              <tbody>
                {courses.map((course) => (
                  <tr key={course.code}>
                    <td>
                      <span className="code-tag">{course.code}</span>
                    </td>
                    <td>
                      <div style={{ fontWeight: 700, color: '#0F172A' }}>{course.title}</div>
                      <div className="text-xs text-muted">Section {course.section}</div>
                    </td>
                    <td>
                      <span
                        className={`badge ${
                          course.type === 'Lab'
                            ? 'badge-gold'
                            : course.type === 'Elective'
                            ? 'badge-info'
                            : 'badge-navy'
                        }`}
                      >
                        {course.type}
                      </span>
                    </td>
                    <td style={{ fontWeight: 700 }}>{course.credits}</td>
                    <td>{course.faculty}</td>
                    <td>
                      <div className="text-sm">{course.schedule}</div>
                      <div className="text-xs text-muted">{course.room}</div>
                    </td>
                    <td>
                      <div className="flex-center" style={{ gap: 6 }}>
                        <button
                          type="button"
                          className="btn btn-outline btn-sm"
                          onClick={() => setSelectedCourse(course)}
                        >
                          <Info size={14} /> Details
                        </button>
                        {course.type === 'Elective' && (
                          <button
                            type="button"
                            className="btn btn-danger-outline btn-sm"
                            onClick={() => handleDrop(course.code)}
                          >
                            <Trash2 size={14} /> Drop
                          </button>
                        )}
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      ) : (
        <div className="stack-md">
          <div className="alert-banner alert-info">
            <Info size={18} style={{ flexShrink: 0, marginTop: 2 }} />
            <span>
              <strong>Registration Policy:</strong> Maximum load is <strong>18 credit hours</strong>.
              You can add available BSSE electives below if prerequisites are satisfied. Core
              courses require a Registrar petition via S3 Support to drop.
            </span>
          </div>

          {availableElectives.length === 0 ? (
            <div className="card">
              <div className="empty-state">
                All sample elective courses are currently registered in your schedule.
              </div>
            </div>
          ) : (
            <div className="grid-3">
              {availableElectives.map((course) => {
                const wouldExceed = totalCredits + course.credits > 18;
                return (
                  <div key={course.code} className="card" style={{ display: 'flex', flexDirection: 'column' }}>
                    <div className="card-body stack-sm" style={{ flex: 1 }}>
                      <div className="flex-between">
                        <span className="code-tag">{course.code}</span>
                        <span className="badge badge-info">{course.credits} CH · Elective</span>
                      </div>
                      <h3 style={{ fontSize: '1rem', marginTop: 4 }}>{course.title}</h3>
                      <p className="text-xs text-muted">{course.description}</p>
                      <div
                        style={{
                          marginTop: 6,
                          paddingTop: 10,
                          borderTop: '1px solid #E2E8F0',
                          fontSize: '0.78rem',
                          color: '#334155',
                        }}
                        className="stack-sm"
                      >
                        <div>
                          <strong>Faculty:</strong> {course.faculty}
                        </div>
                        <div>
                          <strong>Schedule:</strong> {course.schedule}
                        </div>
                        <div>
                          <strong>Venue:</strong> {course.room}
                        </div>
                        <div>
                          <strong>Prerequisite:</strong> {course.prerequisite}
                        </div>
                        <div>
                          <span className="badge badge-success">{course.seatsLeft} seats available</span>
                        </div>
                      </div>
                    </div>
                    <div style={{ padding: '12px 20px 18px' }}>
                      <button
                        type="button"
                        className="btn btn-primary btn-block"
                        disabled={wouldExceed}
                        onClick={() => handleAdd(course)}
                      >
                        <PlusCircle size={15} />
                        {wouldExceed ? 'Exceeds 18 CH Limit' : 'Add Course'}
                      </button>
                    </div>
                  </div>
                );
              })}
            </div>
          )}
        </div>
      )}

      {selectedCourse && (
        <div className="modal-backdrop" onClick={() => setSelectedCourse(null)}>
          <div className="modal-card" onClick={(e) => e.stopPropagation()}>
            <div className="modal-header">
              <div>
                <span className="code-tag" style={{ marginBottom: 6, display: 'inline-block' }}>
                  {selectedCourse.code}
                </span>
                <h3>{selectedCourse.title}</h3>
              </div>
              <button
                type="button"
                className="btn-ghost"
                onClick={() => setSelectedCourse(null)}
                aria-label="Close"
              >
                <X size={18} />
              </button>
            </div>
            <div className="modal-body stack-md">
              <p className="text-sm" style={{ color: '#334155' }}>
                {selectedCourse.description}
              </p>
              <div className="grid-2" style={{ gap: 12, fontSize: '0.84rem' }}>
                <div style={{ background: '#F8FAFC', padding: 12, borderRadius: 8, border: '1px solid #E2E8F0' }}>
                  <div className="text-xs text-muted">Instructor</div>
                  <div style={{ fontWeight: 700 }}>{selectedCourse.faculty}</div>
                </div>
                <div style={{ background: '#F8FAFC', padding: 12, borderRadius: 8, border: '1px solid #E2E8F0' }}>
                  <div className="text-xs text-muted">Credits / Type</div>
                  <div style={{ fontWeight: 700 }}>
                    {selectedCourse.credits} CH ({selectedCourse.type})
                  </div>
                </div>
                <div style={{ background: '#F8FAFC', padding: 12, borderRadius: 8, border: '1px solid #E2E8F0' }}>
                  <div className="text-xs text-muted">Schedule &amp; Venue</div>
                  <div style={{ fontWeight: 700 }}>{selectedCourse.room}</div>
                  <div className="text-xs text-muted">{selectedCourse.schedule}</div>
                </div>
                <div style={{ background: '#F8FAFC', padding: 12, borderRadius: 8, border: '1px solid #E2E8F0' }}>
                  <div className="text-xs text-muted">Prerequisite</div>
                  <div style={{ fontWeight: 700 }}>{selectedCourse.prerequisite}</div>
                </div>
              </div>
            </div>
            <div className="modal-footer">
              <button type="button" className="btn btn-primary" onClick={() => setSelectedCourse(null)}>
                Close
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
