import React, { useState } from 'react';
import { PortalProvider, usePortal } from './context/PortalContext';
import { LoginPage } from './components/LoginPage';
import { Sidebar } from './components/Sidebar';
import { Topbar } from './components/Topbar';
import { FloatingAdvisorWidget } from './components/FloatingAdvisorWidget';
import { Dashboard } from './pages/Dashboard';
import { Courses } from './pages/Courses';
import { Attendance } from './pages/Attendance';
import { Timetable } from './pages/Timetable';
import { Transcript } from './pages/Transcript';
import { FeeLedger } from './pages/FeeLedger';
import { SupportS3 } from './pages/SupportS3';
import { AIAdvisor } from './pages/AIAdvisor';

function PortalShell() {
  const { isAuthenticated, activePage } = usePortal();
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);

  if (!isAuthenticated) {
    return <LoginPage />;
  }

  const renderPage = () => {
    switch (activePage) {
      case 'courses':
        return <Courses />;
      case 'attendance':
        return <Attendance />;
      case 'timetable':
        return <Timetable />;
      case 'transcript':
        return <Transcript />;
      case 'fees':
        return <FeeLedger />;
      case 'support':
        return <SupportS3 />;
      case 'ai-advisor':
        return <AIAdvisor />;
      case 'dashboard':
      default:
        return <Dashboard />;
    }
  };

  return (
    <div className="app-shell">
      <Sidebar mobileOpen={mobileMenuOpen} onClose={() => setMobileMenuOpen(false)} />
      <div className="main-wrap">
        <Topbar onOpenMobileMenu={() => setMobileMenuOpen(true)} />
        <main className="page-content">{renderPage()}</main>
      </div>
      <FloatingAdvisorWidget />
    </div>
  );
}

export default function App() {
  return (
    <PortalProvider>
      <PortalShell />
    </PortalProvider>
  );
}
