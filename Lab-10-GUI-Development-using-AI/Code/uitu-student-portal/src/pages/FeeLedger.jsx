import React, { useState } from 'react';
import { Receipt, Printer, CheckCircle2, Clock, X, Copy, Check } from 'lucide-react';
import { usePortal } from '../context/PortalContext';
import { UituLogo } from '../components/UituLogo';

export function FeeLedger() {
  const { fees, student } = usePortal();
  const [activeVoucher, setActiveVoucher] = useState(null);
  const [copiedId, setCopiedId] = useState(false);

  const pendingTotal = fees
    .filter((v) => v.status === 'Pending')
    .reduce((sum, v) => sum + v.amount, 0);
  const paidTotal = fees
    .filter((v) => v.status === 'Paid')
    .reduce((sum, v) => sum + v.amount, 0);

  const handleCopyConsumer = (consumerNo) => {
    if (navigator.clipboard) {
      navigator.clipboard.writeText(consumerNo);
    }
    setCopiedId(true);
    window.setTimeout(() => setCopiedId(false), 1800);
  };

  return (
    <div className="stack-lg">
      {/* Financial Summary Cards */}
      <section className="grid-3">
        <div className="kpi-card">
          <div>
            <div className="kpi-label">Pending Balance</div>
            <div className="kpi-value" style={{ color: pendingTotal ? '#D97706' : '#059669' }}>
              Rs. {pendingTotal.toLocaleString()}
            </div>
            <div className="kpi-sub">
              {pendingTotal ? '1 active voucher due Jan 10, 2027' : 'All dues cleared'}
            </div>
          </div>
          <div className="kpi-icon" style={{ background: '#FFFBEB', color: '#D97706' }}>
            <Clock size={22} />
          </div>
        </div>

        <div className="kpi-card">
          <div>
            <div className="kpi-label">Total Paid (Recorded)</div>
            <div className="kpi-value" style={{ color: '#059669' }}>
              Rs. {paidTotal.toLocaleString()}
            </div>
            <div className="kpi-sub">{fees.filter((f) => f.status === 'Paid').length} vouchers settled</div>
          </div>
          <div className="kpi-icon" style={{ background: '#ECFDF5', color: '#059669' }}>
            <CheckCircle2 size={22} />
          </div>
        </div>

        <div className="kpi-card">
          <div>
            <div className="kpi-label">Online Payment Mode</div>
            <div className="kpi-value" style={{ fontSize: '1.25rem' }}>
              1Link / Kuickpay
            </div>
            <div className="kpi-sub">HBL Branches &amp; Mobile Banking</div>
          </div>
          <div className="kpi-icon" style={{ background: '#EAF0FA', color: '#0B2C5D' }}>
            <Receipt size={22} />
          </div>
        </div>
      </section>

      {/* Voucher History Table */}
      <div className="card">
        <div className="card-header">
          <div>
            <h3 className="card-title">
              <Receipt size={18} color="#0B2C5D" />
              Fee Vouchers &amp; Ledger History
            </h3>
            <p className="card-subtitle">Click &quot;View Challan&quot; to inspect breakdown or print voucher</p>
          </div>
        </div>
        <div className="table-wrap">
          <table className="data-table">
            <thead>
              <tr>
                <th>Voucher ID</th>
                <th>Semester &amp; Description</th>
                <th>Due Date</th>
                <th>Amount (PKR)</th>
                <th>Status</th>
                <th>Action</th>
              </tr>
            </thead>
            <tbody>
              {fees.map((v) => (
                <tr key={v.id}>
                  <td>
                    <span className="code-tag">{v.id}</span>
                  </td>
                  <td>
                    <div style={{ fontWeight: 700, color: '#0F172A' }}>{v.title}</div>
                    <div className="text-xs text-muted">
                      {v.semester} · Consumer ID: {v.consumerNo}
                    </div>
                  </td>
                  <td>
                    <div>{v.dueDate}</div>
                    {v.paidDate && <div className="text-xs text-muted">Paid: {v.paidDate}</div>}
                  </td>
                  <td style={{ fontWeight: 800, color: '#071D40' }}>Rs. {v.amount.toLocaleString()}</td>
                  <td>
                    <span className={`badge ${v.status === 'Paid' ? 'badge-success' : 'badge-warning'}`}>
                      {v.status}
                    </span>
                  </td>
                  <td>
                    <button
                      type="button"
                      className={`btn btn-sm ${v.status === 'Pending' ? 'btn-primary' : 'btn-outline'}`}
                      onClick={() => setActiveVoucher(v)}
                    >
                      <Printer size={14} />
                      View Challan
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Bank Fee Challan Modal */}
      {activeVoucher && (
        <div className="modal-backdrop" onClick={() => setActiveVoucher(null)}>
          <div className="modal-card modal-lg" onClick={(e) => e.stopPropagation()}>
            <div className="modal-header no-print">
              <h3>Bank Fee Challan Preview</h3>
              <button
                type="button"
                className="btn-ghost"
                onClick={() => setActiveVoucher(null)}
                aria-label="Close"
              >
                <X size={18} />
              </button>
            </div>
            <div className="modal-body">
              <div className="challan-sheet">
                <div className="challan-head">
                  <UituLogo light subtitle="Accounts & Finance Office · Bank Copy / Student Copy" />
                  <div style={{ textAlign: 'right' }}>
                    <div style={{ fontSize: '0.74rem', opacity: 0.78 }}>Voucher No.</div>
                    <div style={{ fontWeight: 800, fontSize: '1rem', color: '#FDE68A' }}>
                      {activeVoucher.id}
                    </div>
                  </div>
                </div>
                <div className="challan-body">
                  <div className="challan-grid">
                    <div>
                      <span className="text-muted">Student Name:</span>{' '}
                      <strong>{student.name}</strong>
                    </div>
                    <div>
                      <span className="text-muted">Roll Number:</span>{' '}
                      <strong>{student.rollNo}</strong>
                    </div>
                    <div>
                      <span className="text-muted">Program / Term:</span>{' '}
                      <strong>
                        {student.program} ({activeVoucher.semester})
                      </strong>
                    </div>
                    <div>
                      <span className="text-muted">Due Date:</span>{' '}
                      <strong style={{ color: activeVoucher.status === 'Pending' ? '#B91C1C' : '#059669' }}>
                        {activeVoucher.dueDate}
                      </strong>
                    </div>
                    <div>
                      <span className="text-muted">Issue Date:</span>{' '}
                      <strong>{activeVoucher.issueDate}</strong>
                    </div>
                    <div>
                      <span className="text-muted">Status:</span>{' '}
                      <span className={`badge ${activeVoucher.status === 'Paid' ? 'badge-success' : 'badge-warning'}`}>
                        {activeVoucher.status}
                      </span>
                    </div>
                  </div>

                  <div style={{ marginBottom: 14 }}>
                    <div
                      style={{
                        fontSize: '0.78rem',
                        fontWeight: 700,
                        textTransform: 'uppercase',
                        color: '#64748B',
                        marginBottom: 6,
                      }}
                    >
                      Fee Breakdown — {activeVoucher.title}
                    </div>
                    {activeVoucher.breakdown.map((row) => (
                      <div key={row.item} className="challan-row" style={{ borderBottom: '1px solid #F1F5F9' }}>
                        <span>{row.item}</span>
                        <strong>Rs. {row.amount.toLocaleString()}</strong>
                      </div>
                    ))}
                    <div className="challan-total">
                      <span>Total Payable Amount</span>
                      <span>PKR {activeVoucher.amount.toLocaleString()}</span>
                    </div>
                  </div>

                  <div
                    style={{
                      background: '#F8FAFC',
                      border: '1px solid #E2E8F0',
                      borderRadius: 8,
                      padding: '12px 14px',
                      display: 'flex',
                      justifyContent: 'space-between',
                      alignItems: 'center',
                      flexWrap: 'wrap',
                      gap: 10,
                    }}
                  >
                    <div style={{ fontSize: '0.82rem' }}>
                      <div className="text-muted">1Link / Kuickpay Consumer Number</div>
                      <div style={{ fontFamily: 'monospace', fontWeight: 800, fontSize: '1.05rem', color: '#0B2C5D' }}>
                        {activeVoucher.consumerNo}
                      </div>
                      <div className="text-xs text-muted">{activeVoucher.bank}</div>
                    </div>
                    <button
                      type="button"
                      className="btn btn-outline btn-sm no-print"
                      onClick={() => handleCopyConsumer(activeVoucher.consumerNo)}
                    >
                      {copiedId ? <Check size={14} color="#059669" /> : <Copy size={14} />}
                      {copiedId ? 'Copied!' : 'Copy Consumer ID'}
                    </button>
                  </div>
                </div>
              </div>
            </div>
            <div className="modal-footer no-print">
              <button type="button" className="btn btn-outline" onClick={() => setActiveVoucher(null)}>
                Close
              </button>
              <button type="button" className="btn btn-primary" onClick={() => window.print()}>
                <Printer size={15} />
                Print Challan
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
