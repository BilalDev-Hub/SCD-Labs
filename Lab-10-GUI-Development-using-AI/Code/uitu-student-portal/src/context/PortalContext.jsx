import React, { createContext, useContext, useMemo, useState } from 'react';
import {
  INITIAL_STUDENT,
  INITIAL_COURSES,
  AVAILABLE_ELECTIVES,
  ATTENDANCE_RECORDS,
  TIMETABLE,
  TRANSCRIPT_HISTORY,
  FEE_VOUCHERS,
  INITIAL_TICKETS,
  ANNOUNCEMENTS,
  INITIAL_NOTIFICATIONS,
  CAMPUS_QUICK_HELP,
  INITIAL_CHAT_MESSAGE,
} from '../data/mockPortalData';
import { generateAdvisorResponse } from '../utils/advisorEngine';

const PortalContext = createContext(null);

export function PortalProvider({ children }) {
  const [isAuthenticated, setIsAuthenticated] = useState(false);
  const [student, setStudent] = useState(INITIAL_STUDENT);
  const [activePage, setActivePage] = useState('dashboard');
  const [selectedSemester, setSelectedSemester] = useState('Fall 2026');
  const [courses, setCourses] = useState(INITIAL_COURSES);
  const [availableElectives, setAvailableElectives] = useState(AVAILABLE_ELECTIVES);
  const [attendance, setAttendance] = useState(ATTENDANCE_RECORDS);
  const [tickets, setTickets] = useState(INITIAL_TICKETS);
  const [notifications, setNotifications] = useState(INITIAL_NOTIFICATIONS);
  const [chatMessages, setChatMessages] = useState([INITIAL_CHAT_MESSAGE]);
  const [isBotTyping, setIsBotTyping] = useState(false);
  const [isWidgetOpen, setIsWidgetOpen] = useState(false);

  const login = (rollNoInput) => {
    const cleaned = (rollNoInput || '').trim().toUpperCase();
    if (cleaned && cleaned !== INITIAL_STUDENT.rollNo) {
      setStudent((prev) => ({
        ...prev,
        rollNo: cleaned,
        email: `${cleaned.toLowerCase()}@students.uitu.edu.pk`,
      }));
    }
    setActivePage('dashboard');
    setIsAuthenticated(true);
  };

  const logout = () => {
    setIsAuthenticated(false);
    setIsWidgetOpen(false);
  };

  const navigateTo = (page) => {
    setActivePage(page);
    if (page === 'ai-advisor') {
      setIsWidgetOpen(false);
    }
    window.scrollTo({ top: 0, behavior: 'smooth' });
  };

  const registerCourse = (course) => {
    const totalCredits = courses.reduce((sum, c) => sum + c.credits, 0);
    if (totalCredits + course.credits > 18) {
      return { ok: false, message: 'Cannot exceed UITU semester limit of 18 credit hours.' };
    }
    setCourses((prev) => [...prev, course]);
    setAvailableElectives((prev) => prev.filter((e) => e.code !== course.code));
    setAttendance((prev) => ({
      ...prev,
      [course.code]: { attended: 0, total: 0, sessions: [] },
    }));
    return { ok: true, message: `${course.code} added to Fall 2026 schedule.` };
  };

  const dropCourse = (courseCode) => {
    const target = courses.find((c) => c.code === courseCode);
    if (!target) return { ok: false, message: 'Course not found.' };
    if (target.type !== 'Elective') {
      return { ok: false, message: 'Core courses can only be dropped via Registrar / S3 petition.' };
    }
    setCourses((prev) => prev.filter((c) => c.code !== courseCode));
    setAvailableElectives((prev) => [...prev, target]);
    return { ok: true, message: `${courseCode} dropped successfully.` };
  };

  const createTicket = (ticketData) => {
    const id = `S3-2026-${Math.floor(1500 + Math.random() * 400)}`;
    const today = new Date().toISOString().slice(0, 10);
    const newTicket = {
      id,
      status: 'Open',
      createdAt: today,
      updatedAt: today,
      ...ticketData,
    };
    setTickets((prev) => [newTicket, ...prev]);
    return newTicket;
  };

  const markAllNotificationsRead = () => {
    setNotifications((prev) => prev.map((n) => ({ ...n, unread: false })));
  };

  const sendAdvisorMessage = (text) => {
    const cleaned = (text || '').trim();
    if (!cleaned || isBotTyping) return;

    const now = new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
    const userMsg = {
      id: `user-${Date.now()}`,
      role: 'user',
      timestamp: now,
      text: cleaned,
    };
    setChatMessages((prev) => [...prev, userMsg]);
    setIsBotTyping(true);

    const snapshot = {
      student,
      courses,
      attendance,
      timetable: TIMETABLE,
      transcript: TRANSCRIPT_HISTORY,
      fees: FEE_VOUCHERS,
      tickets,
      campusHelp: CAMPUS_QUICK_HELP,
    };

    window.setTimeout(() => {
      const reply = generateAdvisorResponse(cleaned, snapshot);
      const botMsg = {
        id: `bot-${Date.now() + 1}`,
        role: 'bot',
        timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
        ...reply,
      };
      setChatMessages((prev) => [...prev, botMsg]);
      setIsBotTyping(false);
    }, 360);
  };

  const resetAdvisorChat = () => {
    setChatMessages([INITIAL_CHAT_MESSAGE]);
  };

  const toggleWidget = (force) => {
    setIsWidgetOpen((prev) => (typeof force === 'boolean' ? force : !prev));
  };

  const value = useMemo(
    () => ({
      isAuthenticated,
      student,
      activePage,
      selectedSemester,
      courses,
      availableElectives,
      attendance,
      timetable: TIMETABLE,
      transcript: TRANSCRIPT_HISTORY,
      fees: FEE_VOUCHERS,
      tickets,
      announcements: ANNOUNCEMENTS,
      notifications,
      campusHelp: CAMPUS_QUICK_HELP,
      chatMessages,
      isBotTyping,
      isWidgetOpen,
      setSelectedSemester,
      login,
      logout,
      navigateTo,
      registerCourse,
      dropCourse,
      createTicket,
      markAllNotificationsRead,
      sendAdvisorMessage,
      resetAdvisorChat,
      toggleWidget,
    }),
    [
      isAuthenticated,
      student,
      activePage,
      selectedSemester,
      courses,
      availableElectives,
      attendance,
      tickets,
      notifications,
      chatMessages,
      isBotTyping,
      isWidgetOpen,
    ]
  );

  return <PortalContext.Provider value={value}>{children}</PortalContext.Provider>;
}

export function usePortal() {
  const ctx = useContext(PortalContext);
  if (!ctx) throw new Error('usePortal must be used inside PortalProvider');
  return ctx;
}
