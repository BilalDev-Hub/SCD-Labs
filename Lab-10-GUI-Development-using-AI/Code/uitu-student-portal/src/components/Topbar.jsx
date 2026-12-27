import React, { useState, useRef, useEffect } from 'react';
import { Bell, Menu, Sparkles, LogOut, CheckCheck } from 'lucide-react';
import { SEMESTERS } from '../data/mockPortalData';
import { usePortal } from '../context/PortalContext';

const PAGE_TITLES = {
  dashboard: { title: 'Dashboard', crumb: 'Home / Overview' },
  courses: { title: 'Courses & Registration', crumb: 'Academic / Courses' },
  attendance: { title: 'Attendance Tracker', crumb: 'Academic / Attendance' },
  timetable: { title: 'Class Timetable', crumb: 'Academic / Weekly Schedule' },
  transcript: { title: 'Provisional Transcript', crumb: 'Academic / Results & GPA' },
  fees: { title: 'Fee Ledger & Challan', crumb: 'Finance / Vouchers' },
  support: { title: 'S3 Support System', crumb: 'Services / Student Helpdesk' },
  'ai-advisor': { title: 'AI Academic Advisor & Quick Help', crumb: 'Assistant / UITU AI Hub' },
};

export function Topbar({ onOpenMobileMenu }) {
  const {
    activePage,
    selectedSemester,
    setSelectedSemester,
    notifications,
    markAllNotificationsRead,
    navigateTo,
    toggleWidget,
    logout,
  } = usePortal();

  const [notifOpen, setNotifOpen] = useState(false);
  const popRef = useRef(null);

  const unreadCount = notifications.filter((n) => n.unread).length;
  const meta = PAGE_TITLES[activePage] || PAGE_TITLES.dashboard;

  useEffect(() => {
    const handleClick = (e) => {
      if (popRef.current && !popRef.current.contains(e.target)) {
        setNotifOpen(false);
      }
    };
    document.addEventListener('mousedown', handleClick);
    return () => document.removeEventListener('mousedown', handleClick);
  }, []);

  return (
    <header className="topbar">
      <div className="topbar-left">
        <button
          type="button"
          className="mobile-menu-btn"
          onClick={onOpenMobileMenu}
          aria-label="Open menu"
        >
          <Menu size={19} />
        </button>
        <div style={{ minWidth: 0 }}>
          <div className="topbar-title">{meta.title}</div>
          <div className="topbar-crumb">{meta.crumb}</div>
        </div>
      </div>

      <div className="topbar-right">
        <select
          className="semester-select"
          value={selectedSemester}
          onChange={(e) => setSelectedSemester(e.target.value)}
          aria-label="Select semester"
        >
          {SEMESTERS.map((sem) => (
            <option key={sem} value={sem}>
              {sem}
            </option>
          ))}
        </select>

        {activePage !== 'ai-advisor' && (
          <button
            type="button"
            className="ask-ai-pill"
            onClick={() => toggleWidget(true)}
            title="Open UITU AI Academic Advisor"
          >
            <Sparkles size={15} color="#B8880F" />
            <span>Ask AI Advisor</span>
          </button>
        )}

        <div className="notif-popover-wrap" ref={popRef}>
          <button
            type="button"
            className="icon-btn"
            onClick={() => setNotifOpen((o) => !o)}
            aria-label="Notifications"
          >
            <Bell size={18} />
            {unreadCount > 0 && <span className="notif-dot">{unreadCount}</span>}
          </button>

          {notifOpen && (
            <div className="notif-popover">
              <div className="notif-popover-header">
                <strong style={{ fontSize: '0.88rem' }}>Notifications ({unreadCount} new)</strong>
                {unreadCount > 0 && (
                  <button
                    type="button"
                    className="btn-ghost btn-sm"
                    onClick={markAllNotificationsRead}
                    style={{ fontSize: '0.75rem', display: 'inline-flex', alignItems: 'center', gap: 4 }}
                  >
                    <CheckCheck size={14} /> Mark read
                  </button>
                )}
              </div>
              <div className="notif-list">
                {notifications.map((n) => (
                  <div
                    key={n.id}
                    className={`notif-item ${n.unread ? 'unread' : ''}`}
                    onClick={() => {
                      setNotifOpen(false);
                      navigateTo(n.target);
                    }}
                  >
                    <div className="notif-title">{n.title}</div>
                    <div className="notif-desc">{n.desc}</div>
                    <div className="notif-time">{n.time}</div>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>

        <button
          type="button"
          className="icon-btn"
          onClick={logout}
          title="Sign Out"
          aria-label="Sign out"
        >
          <LogOut size={17} />
        </button>
      </div>
    </header>
  );
}
