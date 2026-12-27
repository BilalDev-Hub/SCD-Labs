import React from 'react';
import {
  LayoutDashboard,
  BookOpen,
  CalendarCheck,
  Clock,
  GraduationCap,
  Receipt,
  LifeBuoy,
  Sparkles,
  LogOut,
  X,
} from 'lucide-react';
import { UituLogo } from './UituLogo';
import { usePortal } from '../context/PortalContext';

export function Sidebar({ mobileOpen, onClose }) {
  const { student, activePage, navigateTo, logout, attendance, courses, fees, tickets } = usePortal();

  const shortAttendanceCount = courses.filter((c) => {
    const rec = attendance[c.code];
    return rec && rec.total > 0 && (rec.attended / rec.total) * 100 < 75;
  }).length;

  const pendingFeeCount = fees.filter((v) => v.status === 'Pending').length;
  const openTicketCount = tickets.filter((t) => t.status !== 'Resolved').length;

  const navGroups = [
    {
      label: 'Academic',
      items: [
        { id: 'dashboard', label: 'Dashboard', icon: LayoutDashboard },
        { id: 'courses', label: 'Courses & Registration', icon: BookOpen },
        {
          id: 'attendance',
          label: 'Attendance',
          icon: CalendarCheck,
          badge: shortAttendanceCount > 0 ? shortAttendanceCount : null,
        },
        { id: 'timetable', label: 'Class Timetable', icon: Clock },
        { id: 'transcript', label: 'Provisional Transcript', icon: GraduationCap },
      ],
    },
    {
      label: 'Finance & Services',
      items: [
        {
          id: 'fees',
          label: 'Fee Ledger & Challan',
          icon: Receipt,
          badge: pendingFeeCount > 0 ? pendingFeeCount : null,
        },
        {
          id: 'support',
          label: 'S3 Support Tickets',
          icon: LifeBuoy,
          badge: openTicketCount > 0 ? openTicketCount : null,
        },
      ],
    },
    {
      label: 'Intelligent Assistant',
      items: [
        {
          id: 'ai-advisor',
          label: 'AI Academic Advisor',
          icon: Sparkles,
          isAi: true,
        },
      ],
    },
  ];

  const handleSelect = (id) => {
    navigateTo(id);
    if (onClose) onClose();
  };

  return (
    <>
      <div className={`sidebar-backdrop ${mobileOpen ? 'open' : ''}`} onClick={onClose} />
      <aside className={`sidebar ${mobileOpen ? 'open' : ''}`}>
        <div className="sidebar-brand">
          <UituLogo light />
          <button
            type="button"
            className="sidebar-close-btn"
            onClick={onClose}
            aria-label="Close navigation"
          >
            <X size={18} />
          </button>
        </div>

        <div className="sidebar-student">
          <div className="student-avatar">{student.initials}</div>
          <div style={{ minWidth: 0 }}>
            <div className="student-meta-name">{student.name}</div>
            <div className="student-meta-id">{student.rollNo}</div>
            <div className="student-meta-prog">
              {student.program} · Sem {student.semester}
            </div>
          </div>
        </div>

        <nav className="sidebar-nav" aria-label="Student Portal Navigation">
          {navGroups.map((group) => (
            <div key={group.label}>
              <div className="nav-section-label">{group.label}</div>
              {group.items.map((item) => {
                const Icon = item.icon;
                const active = activePage === item.id;
                return (
                  <button
                    key={item.id}
                    type="button"
                    className={`nav-item ${item.isAi ? 'nav-ai' : ''} ${active ? 'active' : ''}`}
                    onClick={() => handleSelect(item.id)}
                  >
                    <span className="nav-item-left">
                      <Icon size={17} />
                      <span>{item.label}</span>
                    </span>
                    {item.isAi && <span className="nav-pill-ai">AI NEW</span>}
                    {item.badge && !item.isAi && <span className="nav-pill-count">{item.badge}</span>}
                  </button>
                );
              })}
            </div>
          ))}
        </nav>

        <div className="sidebar-footer">
          <button
            type="button"
            className="nav-item"
            onClick={logout}
            style={{ justifyContent: 'center', background: 'rgba(255,255,255,0.08)' }}
          >
            <LogOut size={16} />
            <span>Sign Out</span>
          </button>
          <div className="sidebar-campus-tag">UIT University · Karachi · Fall 2026</div>
        </div>
      </aside>
    </>
  );
}
