# Lab 10 — GUI Development using AI

- **University:** UIT University, Department of Computer Science
- **Course:** CSE-301 — Software Construction and Development (Fall 2026)
- **Student:** Muhammad Bilal (`24SP-010-SE`)
- **Date:** December 27, 2026
- **Gen-AI Tool Used:** Google Antigravity

## Objective
Graphical User Interface (GUI) Development using AI — replicate the UITU Student Portal (`eDU-Board`) and add custom student-focused features.

## Contents
- `Lab-Manual.pdf` — Completed Lab 10 submission PDF
- `Lab_10_CSE-301_Muhammad_Bilal_24SP-010-SE.docx` — Completed Lab 10 Word document
- `screenshots/` — Desktop UI screenshots (`1440×900`)
- `Code/uitu-student-portal/` — Complete React 18 + Vite 6 source code

## Screenshots of UI

### 1. Login Page
Split-screen institutional UITU eDU-Board login with demo sign-in (`24SP-010-SE`).
![Login Page](screenshots/01-login.png)

### 2. Dashboard
Welcome banner for Muhammad Bilal, short attendance alert (`CSC-308`), 4 KPI cards, upcoming classes, and attendance bars.
![Dashboard](screenshots/02-dashboard.png)

### 3. Attendance Tracker
Course-wise 75% policy cards and session-by-session lecture log table.
![Attendance Tracker](screenshots/03-attendance.png)

### 4. Fee Ledger & Printable Challan Modal
Pending Rs. 64,500 voucher preview for Muhammad Bilal (`24SP-010-SE`) with 1Link / Kuickpay Consumer Number.
![Fee Ledger and Challan](screenshots/04-fee-challan.png)

### 5. Added Feature — UITU AI Academic Advisor Chat Hub
Live student context strip and interactive advisor replies for 75% attendance and 3.70 CGPA target.
![AI Academic Advisor](screenshots/05-ai-advisor.png)

### 6. Added Feature — Campus Quick Help & Offices Directory
Expanded FAQ accordion and UITU campus offices directory.
![Campus Quick Help](screenshots/06-quick-help.png)

## UI Codebase
- **Project Location:** `Code/uitu-student-portal/`
- **Tech Stack:** React 18, Vite 6, Lucide Icons, Custom Institutional CSS Design System (UITU Navy `#0B2C5D` & Gold `#D4A017`).

```text
Code/uitu-student-portal/
├── index.html
├── package.json
├── vite.config.js
└── src/
    ├── main.jsx
    ├── App.jsx
    ├── index.css
    ├── context/
    │   └── PortalContext.jsx
    ├── data/
    │   └── mockPortalData.js
    ├── utils/
    │   └── advisorEngine.js
    ├── components/
    │   ├── UituLogo.jsx
    │   ├── LoginPage.jsx
    │   ├── Sidebar.jsx
    │   ├── Topbar.jsx
    │   └── FloatingAdvisorWidget.jsx
    └── pages/
        ├── Dashboard.jsx
        ├── Courses.jsx
        ├── Attendance.jsx
        ├── Timetable.jsx
        ├── Transcript.jsx
        ├── FeeLedger.jsx
        ├── SupportS3.jsx
        └── AIAdvisor.jsx
```

## How to Run Locally
```bash
cd Code/uitu-student-portal
npm install
npm run dev
```
Open `http://127.0.0.1:5173` and click **Sign In as Demo Student (`24SP-010-SE`)**.

For a production build:
```bash
npm run build
```

*(Windows PowerShell note: if script execution policy blocks `npm.ps1`, use `npm.cmd run dev`.)*

## Added Feature: UITU AI Academic Advisor Chatbot & Campus Quick Help Hub
- **Problem Statement:** Students using traditional campus portals must click across multiple pages (Attendance, Transcripts, Timetable, Fee Ledger, S3 Support) to answer everyday academic questions.
- **Dual Access Points:**
  1. **Full-Page Hub (`AI Academic Advisor`):** Live student snapshot strip, rich interactive chat workspace with structured summary cards and deep-link buttons, and a searchable **Campus Quick Help & Offices** directory.
  2. **Global Floating Widget (`AI Advisor` button):** Bottom-right chat drawer synced with the same conversation history across every portal page.
- **Key Capabilities:**
  - **75% Attendance Safety & Recovery Calculator:** Safe absences `floor(attended / 0.75 - total)` and recovery classes `ceil((0.75 * total - attended) / 0.25)` — flagging `CSC-308` (`72.2%`) as needing **2 consecutive classes** and `CSC-305` (`76.5%`) as having **0 safe absences left**.
  - **Target CGPA / SGPA Solver:** Parses natural-language GPA targets against completed credits (`72`) and current semester load (`16 CH`).
  - **Live Timetable, Room & Fee Queries:** Shows daily schedules, pending dues, due dates, and the 1Link / Kuickpay Consumer Number with a jump link to the printable Bank Fee Challan.
  - **S3 Support, Transcripts & Campus Quick Help:** Searchable FAQs and office directory (Registrar, Examinations, Accounts, CS Dept, IT Helpdesk, Central Library).
- **Privacy-First:** Runs locally via deterministic `advisorEngine.js` with zero external API keys required.

## Verification Summary
- Production build (`npm run build`) succeeded with zero errors.
- Verified in a live browser (`http://127.0.0.1:5173`) with **0 console errors** across all portal views, AI Advisor queries, FAQ search, and the floating chat drawer.
