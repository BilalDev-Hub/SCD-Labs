import React, { useState } from 'react';
import { LifeBuoy, Plus, X, CheckCircle2, Clock, FolderOpen, Inbox } from 'lucide-react';
import { usePortal } from '../context/PortalContext';

export function SupportS3() {
  const { tickets, createTicket, student } = usePortal();
  const [statusFilter, setStatusFilter] = useState('ALL');
  const [showCompose, setShowCompose] = useState(false);
  const [toast, setToast] = useState('');

  const [form, setForm] = useState({
    subject: '',
    department: 'Office of the Registrar',
    category: 'Documents',
    priority: 'Medium',
    description: '',
  });

  const filtered =
    statusFilter === 'ALL' ? tickets : tickets.filter((t) => t.status === statusFilter);

  const countBy = (st) => tickets.filter((t) => t.status === st).length;

  const handleSubmit = (e) => {
    e.preventDefault();
    if (!form.subject.trim() || !form.description.trim()) return;
    const created = createTicket(form);
    setShowCompose(false);
    setForm({
      subject: '',
      department: 'Office of the Registrar',
      category: 'Documents',
      priority: 'Medium',
      description: '',
    });
    setToast(`Ticket ${created.id} submitted to ${created.department}.`);
    window.setTimeout(() => setToast(''), 4000);
  };

  return (
    <div className="stack-lg">
      {toast && (
        <div className="alert-banner alert-success">
          <CheckCircle2 size={18} />
          <span>{toast}</span>
        </div>
      )}

      {/* Header */}
      <div className="card">
        <div className="card-body flex-between" style={{ flexWrap: 'wrap', gap: 14 }}>
          <div>
            <h2 style={{ fontSize: '1.2rem' }} className="flex-center">
              <LifeBuoy size={20} color="#0B2C5D" />
              Student Support System (S3)
            </h2>
            <p className="text-sm text-muted" style={{ marginTop: 3 }}>
              Official ticketing bridge (<strong>s3.uitu.edu.pk</strong>) for {student.rollNo} — track queries to
              Registrar, CS Department, Accounts, and IT Cell.
            </p>
          </div>
          <button type="button" className="btn btn-primary" onClick={() => setShowCompose(true)}>
            <Plus size={16} />
            Compose New Ticket
          </button>
        </div>
      </div>

      {/* KPI Strip */}
      <section className="grid-4">
        <div className="kpi-card">
          <div>
            <div className="kpi-label">Total Tickets</div>
            <div className="kpi-value">{tickets.length}</div>
          </div>
          <div className="kpi-icon" style={{ background: '#EAF0FA', color: '#0B2C5D' }}>
            <Inbox size={20} />
          </div>
        </div>
        <div className="kpi-card">
          <div>
            <div className="kpi-label">Open</div>
            <div className="kpi-value" style={{ color: '#DC2626' }}>
              {countBy('Open')}
            </div>
          </div>
          <div className="kpi-icon" style={{ background: '#FEF2F2', color: '#DC2626' }}>
            <FolderOpen size={20} />
          </div>
        </div>
        <div className="kpi-card">
          <div>
            <div className="kpi-label">In Progress</div>
            <div className="kpi-value" style={{ color: '#D97706' }}>
              {countBy('In Progress')}
            </div>
          </div>
          <div className="kpi-icon" style={{ background: '#FFFBEB', color: '#D97706' }}>
            <Clock size={20} />
          </div>
        </div>
        <div className="kpi-card">
          <div>
            <div className="kpi-label">Resolved</div>
            <div className="kpi-value" style={{ color: '#059669' }}>
              {countBy('Resolved')}
            </div>
          </div>
          <div className="kpi-icon" style={{ background: '#ECFDF5', color: '#059669' }}>
            <CheckCircle2 size={20} />
          </div>
        </div>
      </section>

      {/* Tickets Table */}
      <div className="card">
        <div className="card-header" style={{ flexWrap: 'wrap' }}>
          <h3 className="card-title">Submitted Requests</h3>
          <div className="tabs">
            {['ALL', 'Open', 'In Progress', 'Resolved'].map((st) => (
              <button
                key={st}
                type="button"
                className={`tab-btn ${statusFilter === st ? 'active' : ''}`}
                onClick={() => setStatusFilter(st)}
                style={{ padding: '6px 12px', fontSize: '0.79rem' }}
              >
                {st === 'ALL' ? 'All' : st}
              </button>
            ))}
          </div>
        </div>
        <div className="table-wrap">
          {filtered.length === 0 ? (
            <div className="empty-state">No tickets match this filter.</div>
          ) : (
            <table className="data-table">
              <thead>
                <tr>
                  <th>Ticket ID</th>
                  <th>Subject &amp; Details</th>
                  <th>Department</th>
                  <th>Priority</th>
                  <th>Updated</th>
                  <th>Status</th>
                </tr>
              </thead>
              <tbody>
                {filtered.map((t) => (
                  <tr key={t.id}>
                    <td>
                      <span className="code-tag">{t.id}</span>
                    </td>
                    <td style={{ maxWidth: 340 }}>
                      <div style={{ fontWeight: 700, color: '#0F172A' }}>{t.subject}</div>
                      <div className="text-xs text-muted" style={{ marginTop: 2 }}>
                        {t.description}
                      </div>
                    </td>
                    <td>
                      <div>{t.department}</div>
                      <div className="text-xs text-muted">{t.category}</div>
                    </td>
                    <td>
                      <span
                        className={`badge ${
                          t.priority === 'High'
                            ? 'badge-danger'
                            : t.priority === 'Medium'
                            ? 'badge-warning'
                            : 'badge-neutral'
                        }`}
                      >
                        {t.priority}
                      </span>
                    </td>
                    <td className="text-xs">{t.updatedAt}</td>
                    <td>
                      <span
                        className={`badge ${
                          t.status === 'Resolved'
                            ? 'badge-success'
                            : t.status === 'In Progress'
                            ? 'badge-info'
                            : 'badge-danger'
                        }`}
                      >
                        {t.status}
                      </span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </div>
      </div>

      {/* Compose New Ticket Modal */}
      {showCompose && (
        <div className="modal-backdrop" onClick={() => setShowCompose(false)}>
          <div className="modal-card" onClick={(e) => e.stopPropagation()}>
            <div className="modal-header">
              <h3>Compose S3 Support Ticket</h3>
              <button
                type="button"
                className="btn-ghost"
                onClick={() => setShowCompose(false)}
                aria-label="Close"
              >
                <X size={18} />
              </button>
            </div>
            <form onSubmit={handleSubmit}>
              <div className="modal-body stack-md">
                <div>
                  <label className="form-label" htmlFor="ticket-subject">
                    Subject
                  </label>
                  <input
                    id="ticket-subject"
                    type="text"
                    required
                    className="form-control"
                    placeholder="e.g., Official transcript request for scholarship"
                    value={form.subject}
                    onChange={(e) => setForm({ ...form, subject: e.target.value })}
                  />
                </div>
                <div className="grid-2" style={{ gap: 12 }}>
                  <div>
                    <label className="form-label" htmlFor="ticket-dept">
                      Department
                    </label>
                    <select
                      id="ticket-dept"
                      className="form-control"
                      value={form.department}
                      onChange={(e) => setForm({ ...form, department: e.target.value })}
                    >
                      <option>Office of the Registrar</option>
                      <option>Computer Science Dept</option>
                      <option>Controller of Examinations</option>
                      <option>Accounts &amp; Finance Office</option>
                      <option>IT Support Helpdesk</option>
                    </select>
                  </div>
                  <div>
                    <label className="form-label" htmlFor="ticket-priority">
                      Priority
                    </label>
                    <select
                      id="ticket-priority"
                      className="form-control"
                      value={form.priority}
                      onChange={(e) => setForm({ ...form, priority: e.target.value })}
                    >
                      <option>Low</option>
                      <option>Medium</option>
                      <option>High</option>
                    </select>
                  </div>
                </div>
                <div>
                  <label className="form-label" htmlFor="ticket-desc">
                    Description
                  </label>
                  <textarea
                    id="ticket-desc"
                    rows={4}
                    required
                    className="form-control"
                    placeholder="Explain your request clearly, including course codes or dates if applicable..."
                    value={form.description}
                    onChange={(e) => setForm({ ...form, description: e.target.value })}
                  />
                </div>
              </div>
              <div className="modal-footer">
                <button type="button" className="btn btn-outline" onClick={() => setShowCompose(false)}>
                  Cancel
                </button>
                <button type="submit" className="btn btn-primary">
                  Submit Ticket
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}
