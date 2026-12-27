export const INITIAL_STUDENT = {
  name: 'Muhammad Bilal',
  initials: 'MB',
  rollNo: '24SP-010-SE',
  registrationNo: 'UITU-2024-SP-0010',
  email: '24sp-010-se@students.uitu.edu.pk',
  program: 'BS Software Engineering',
  department: 'Department of Computer Science',
  batch: 'Spring 2024',
  semester: 5,
  currentTerm: 'Fall 2026',
  section: 'BSSE-5A',
  advisor: 'Dr. Muhammad Usman',
  advisorRoom: 'Block A, Room 214',
  campus: 'ST-13, Block 7, Gulshan-e-Iqbal, Karachi',
  cgpa: 3.58,
  completedCredits: 72,
  totalDegreeCredits: 130,
  academicStanding: "Good Standing (Dean's List Eligible)",
  phone: '+92 321 555 0194',
};

export const SEMESTERS = ['Fall 2026', 'Spring 2026', 'Fall 2025', 'Spring 2025', 'Fall 2024'];

export const INITIAL_COURSES = [
  {
    code: 'CSE-301',
    title: 'Software Construction & Development',
    credits: 3,
    type: 'Theory',
    section: '5A',
    faculty: 'Dr. Muhammad Usman',
    room: 'Room B-204',
    schedule: 'Mon & Wed · 09:00 – 10:30 AM',
    color: '#0B2C5D',
    description:
      'Covers software architecture patterns, design principles (SOLID), modular construction, version control workflows, testing strategies, and AI-assisted GUI engineering.',
    prerequisite: 'CSC-201 Software Engineering',
  },
  {
    code: 'CSE-301L',
    title: 'Software Construction & Development Lab',
    credits: 1,
    type: 'Lab',
    section: '5A',
    faculty: 'Engr. Sana Tariq',
    room: 'CS Lab 03',
    schedule: 'Fri · 09:00 – 12:00 PM',
    color: '#D4A017',
    description:
      'Hands-on construction labs including Git collaboration, refactoring, unit testing, CI basics, and Lab 10 GUI development using Generative AI.',
    prerequisite: 'CSE-301 (Co-requisite)',
  },
  {
    code: 'CSC-302',
    title: 'Operating Systems',
    credits: 3,
    type: 'Theory',
    section: '5A',
    faculty: 'Prof. Kamran Qureshi',
    room: 'Room A-108',
    schedule: 'Tue & Thu · 10:45 – 12:15 PM',
    color: '#164488',
    description:
      'Processes, threads, CPU scheduling, synchronization, deadlocks, memory management, virtual memory, and file systems.',
    prerequisite: 'CSC-204 Computer Organization',
  },
  {
    code: 'CSC-305',
    title: 'Design & Analysis of Algorithms',
    credits: 3,
    type: 'Theory',
    section: '5A',
    faculty: 'Dr. Nadia Farooq',
    room: 'Room B-301',
    schedule: 'Mon & Wed · 11:00 – 12:30 PM',
    color: '#0284C7',
    description:
      'Asymptotic analysis, divide-and-conquer, greedy algorithms, dynamic programming, graph algorithms, and NP-completeness.',
    prerequisite: 'CSC-202 Data Structures & Algorithms',
  },
  {
    code: 'CSC-308',
    title: 'Database Management Systems',
    credits: 3,
    type: 'Theory',
    section: '5A',
    faculty: 'Mr. Bilal Ahmed',
    room: 'Room C-102',
    schedule: 'Tue & Thu · 01:30 – 03:00 PM',
    color: '#DC2626',
    description:
      'ER modeling, relational algebra, normalization, SQL querying, indexing, transactions, concurrency control, and recovery.',
    prerequisite: 'CSC-202 Data Structures & Algorithms',
  },
  {
    code: 'MGT-201',
    title: 'Technical & Business Writing',
    credits: 3,
    type: 'Theory',
    section: '5A',
    faculty: 'Ms. Hira Zeeshan',
    room: 'Room A-210',
    schedule: 'Thu · 09:00 – 10:30 AM & Wed · 02:00 – 03:30 PM',
    color: '#059669',
    description:
      'Professional engineering documentation, SRS/design reports, proposals, presentations, and ethical technical communication.',
    prerequisite: 'HUM-101 English Composition',
  },
];

export const AVAILABLE_ELECTIVES = [
  {
    code: 'CSC-321',
    title: 'Human-Computer Interaction',
    credits: 3,
    type: 'Elective',
    section: '5B',
    faculty: 'Dr. Farah Naz',
    room: 'Room B-106',
    schedule: 'Fri · 02:00 – 05:00 PM',
    color: '#7C3AED',
    prerequisite: 'CSC-201 Software Engineering',
    seatsLeft: 7,
    description:
      'Usability engineering, Nielsen heuristics, prototyping, accessibility standards, and user-centered evaluation methods.',
  },
  {
    code: 'CSC-340',
    title: 'Introduction to Artificial Intelligence',
    credits: 3,
    type: 'Elective',
    section: '5A',
    faculty: 'Dr. Imran Shaikh',
    room: 'Room C-204',
    schedule: 'Tue & Thu · 03:15 – 04:45 PM',
    color: '#0F766E',
    prerequisite: 'CSC-202 Data Structures & Algorithms',
    seatsLeft: 4,
    description:
      'Search strategies, constraint satisfaction, knowledge representation, probabilistic reasoning, and foundations of machine learning.',
  },
  {
    code: 'CSC-352',
    title: 'Web Engineering & Cloud Basics',
    credits: 3,
    type: 'Elective',
    section: '5C',
    faculty: 'Mr. Daniyal Raza',
    room: 'CS Lab 01',
    schedule: 'Mon & Wed · 03:30 – 05:00 PM',
    color: '#EA580C',
    prerequisite: 'CSC-202 Data Structures & Algorithms',
    seatsLeft: 12,
    description:
      'RESTful APIs, modern frontend frameworks, authentication flows, containerization, and cloud deployment practices.',
  },
];

function buildSessions(dates, statuses, topicPrefix) {
  return dates.map((date, idx) => ({
    session: idx + 1,
    date,
    topic: `${topicPrefix} — Lecture ${idx + 1}`,
    status: statuses[idx] || 'Present',
  }));
}

const SESSION_DATES_18 = [
  '2026-09-07',
  '2026-09-09',
  '2026-09-14',
  '2026-09-16',
  '2026-09-21',
  '2026-09-23',
  '2026-09-28',
  '2026-09-30',
  '2026-10-05',
  '2026-10-07',
  '2026-10-12',
  '2026-10-14',
  '2026-10-19',
  '2026-10-21',
  '2026-10-26',
  '2026-10-28',
  '2026-11-02',
  '2026-11-04',
];

export const ATTENDANCE_RECORDS = {
  'CSE-301': {
    attended: 16,
    total: 18,
    sessions: buildSessions(
      SESSION_DATES_18,
      ['Present', 'Present', 'Present', 'Present', 'Absent', 'Present', 'Present', 'Present', 'Present', 'Present', 'Present', 'Absent', 'Present', 'Present', 'Present', 'Present', 'Present', 'Present'],
      'Software Construction'
    ),
  },
  'CSE-301L': {
    attended: 9,
    total: 10,
    sessions: buildSessions(
      SESSION_DATES_18.slice(0, 10),
      ['Present', 'Present', 'Present', 'Present', 'Present', 'Absent', 'Present', 'Present', 'Present', 'Present'],
      'SCD Lab Practical'
    ),
  },
  'CSC-302': {
    attended: 15,
    total: 18,
    sessions: buildSessions(
      SESSION_DATES_18,
      ['Present', 'Present', 'Absent', 'Present', 'Present', 'Present', 'Present', 'Absent', 'Present', 'Present', 'Present', 'Present', 'Present', 'Present', 'Absent', 'Present', 'Present', 'Present'],
      'Operating Systems'
    ),
  },
  'CSC-305': {
    attended: 13,
    total: 17,
    sessions: buildSessions(
      SESSION_DATES_18.slice(0, 17),
      ['Present', 'Absent', 'Present', 'Present', 'Present', 'Absent', 'Present', 'Present', 'Absent', 'Present', 'Present', 'Present', 'Absent', 'Present', 'Present', 'Present', 'Present'],
      'Algorithms Analysis'
    ),
  },
  'CSC-308': {
    attended: 13,
    total: 18,
    sessions: buildSessions(
      SESSION_DATES_18,
      ['Present', 'Absent', 'Present', 'Absent', 'Present', 'Present', 'Absent', 'Present', 'Present', 'Present', 'Absent', 'Present', 'Present', 'Present', 'Absent', 'Present', 'Present', 'Present'],
      'Database Systems'
    ),
  },
  'MGT-201': {
    attended: 14,
    total: 16,
    sessions: buildSessions(
      SESSION_DATES_18.slice(0, 16),
      ['Present', 'Present', 'Present', 'Present', 'Present', 'Absent', 'Present', 'Present', 'Present', 'Present', 'Present', 'Absent', 'Present', 'Present', 'Present', 'Present'],
      'Technical Writing'
    ),
  },
};

export const TIMETABLE = {
  Monday: [
    {
      code: 'CSE-301',
      title: 'Software Construction & Development',
      time: '09:00 AM – 10:30 AM',
      room: 'Room B-204',
      faculty: 'Dr. Muhammad Usman',
      type: 'Theory',
    },
    {
      code: 'CSC-305',
      title: 'Design & Analysis of Algorithms',
      time: '11:00 AM – 12:30 PM',
      room: 'Room B-301',
      faculty: 'Dr. Nadia Farooq',
      type: 'Theory',
    },
  ],
  Tuesday: [
    {
      code: 'CSC-302',
      title: 'Operating Systems',
      time: '10:45 AM – 12:15 PM',
      room: 'Room A-108',
      faculty: 'Prof. Kamran Qureshi',
      type: 'Theory',
    },
    {
      code: 'CSC-308',
      title: 'Database Management Systems',
      time: '01:30 PM – 03:00 PM',
      room: 'Room C-102',
      faculty: 'Mr. Bilal Ahmed',
      type: 'Theory',
    },
  ],
  Wednesday: [
    {
      code: 'CSE-301',
      title: 'Software Construction & Development',
      time: '09:00 AM – 10:30 AM',
      room: 'Room B-204',
      faculty: 'Dr. Muhammad Usman',
      type: 'Theory',
    },
    {
      code: 'CSC-305',
      title: 'Design & Analysis of Algorithms',
      time: '11:00 AM – 12:30 PM',
      room: 'Room B-301',
      faculty: 'Dr. Nadia Farooq',
      type: 'Theory',
    },
    {
      code: 'MGT-201',
      title: 'Technical & Business Writing',
      time: '02:00 PM – 03:30 PM',
      room: 'Room A-210',
      faculty: 'Ms. Hira Zeeshan',
      type: 'Theory',
    },
  ],
  Thursday: [
    {
      code: 'MGT-201',
      title: 'Technical & Business Writing',
      time: '09:00 AM – 10:30 AM',
      room: 'Room A-210',
      faculty: 'Ms. Hira Zeeshan',
      type: 'Theory',
    },
    {
      code: 'CSC-302',
      title: 'Operating Systems',
      time: '10:45 AM – 12:15 PM',
      room: 'Room A-108',
      faculty: 'Prof. Kamran Qureshi',
      type: 'Theory',
    },
    {
      code: 'CSC-308',
      title: 'Database Management Systems',
      time: '01:30 PM – 03:00 PM',
      room: 'Room C-102',
      faculty: 'Mr. Bilal Ahmed',
      type: 'Theory',
    },
  ],
  Friday: [
    {
      code: 'CSE-301L',
      title: 'SCD Lab (Lab 10 GUI Project)',
      time: '09:00 AM – 12:00 PM',
      room: 'CS Lab 03',
      faculty: 'Engr. Sana Tariq',
      type: 'Lab',
    },
  ],
};

export const TRANSCRIPT_HISTORY = [
  {
    semester: 'Fall 2023',
    sgpa: 3.42,
    cgpa: 3.42,
    credits: 18,
    courses: [
      { code: 'CSC-101', title: 'Introduction to Computing', credits: 3, grade: 'A-', points: 3.67 },
      { code: 'CSC-102', title: 'Programming Fundamentals', credits: 4, grade: 'A', points: 4.0 },
      { code: 'MTH-101', title: 'Calculus & Analytical Geometry', credits: 3, grade: 'B+', points: 3.33 },
      { code: 'HUM-101', title: 'English Composition', credits: 3, grade: 'B+', points: 3.33 },
      { code: 'PHY-101', title: 'Applied Physics', credits: 3, grade: 'B', points: 3.0 },
      { code: 'ISL-101', title: 'Islamic Studies', credits: 2, grade: 'A-', points: 3.67 },
    ],
  },
  {
    semester: 'Spring 2024',
    sgpa: 3.55,
    cgpa: 3.49,
    credits: 18,
    courses: [
      { code: 'CSC-104', title: 'Object-Oriented Programming', credits: 4, grade: 'A', points: 4.0 },
      { code: 'CSC-106', title: 'Digital Logic Design', credits: 4, grade: 'B+', points: 3.33 },
      { code: 'MTH-104', title: 'Linear Algebra', credits: 3, grade: 'A-', points: 3.67 },
      { code: 'HUM-104', title: 'Communication Skills', credits: 3, grade: 'A-', points: 3.67 },
      { code: 'PST-101', title: 'Pakistan Studies', credits: 2, grade: 'A', points: 4.0 },
      { code: 'MTH-102', title: 'Discrete Structures', credits: 2, grade: 'B', points: 3.0 },
    ],
  },
  {
    semester: 'Fall 2024',
    sgpa: 3.62,
    cgpa: 3.53,
    credits: 18,
    courses: [
      { code: 'CSC-202', title: 'Data Structures & Algorithms', credits: 4, grade: 'A-', points: 3.67 },
      { code: 'CSC-201', title: 'Software Engineering', credits: 3, grade: 'A', points: 4.0 },
      { code: 'CSC-204', title: 'Computer Organization & Assembly', credits: 4, grade: 'B+', points: 3.33 },
      { code: 'MTH-202', title: 'Probability & Statistics', credits: 3, grade: 'A-', points: 3.67 },
      { code: 'CSC-207', title: 'Theory of Automata', credits: 4, grade: 'B+', points: 3.33 },
    ],
  },
  {
    semester: 'Spring 2026',
    sgpa: 3.74,
    cgpa: 3.58,
    credits: 18,
    courses: [
      { code: 'CSC-211', title: 'Computer Networks', credits: 4, grade: 'A', points: 4.0 },
      { code: 'CSC-214', title: 'Software Requirements Engineering', credits: 3, grade: 'A-', points: 3.67 },
      { code: 'CSC-218', title: 'Numerical Computing', credits: 3, grade: 'B+', points: 3.33 },
      { code: 'CSC-220', title: 'Information Security', credits: 3, grade: 'A', points: 4.0 },
      { code: 'MTH-210', title: 'Multivariable Calculus', credits: 3, grade: 'B+', points: 3.33 },
      { code: 'ETH-201', title: 'Professional Practices', credits: 2, grade: 'A', points: 4.0 },
    ],
  },
];

export const FEE_VOUCHERS = [
  {
    id: 'VCH-2026-F-0912',
    semester: 'Fall 2026',
    title: 'Tuition Fee — 2nd Installment (BSSE)',
    issueDate: '2026-12-01',
    dueDate: '2027-01-10',
    amount: 64500,
    status: 'Pending',
    consumerNo: '10023456045912',
    bank: 'Habib Bank Limited (HBL) — All Branches / 1Link / Kuickpay',
    breakdown: [
      { item: 'Tuition Fee (16 Credit Hours × Rs. 3,600)', amount: 57600 },
      { item: 'Computing Lab & Portal Charges', amount: 4500 },
      { item: 'Examination Fee', amount: 1400 },
      { item: 'Student Welfare & Library Fund', amount: 1000 },
    ],
  },
  {
    id: 'VCH-2026-F-0318',
    semester: 'Fall 2026',
    title: 'Tuition Fee — 1st Installment (BSSE)',
    issueDate: '2026-08-20',
    dueDate: '2026-09-12',
    paidDate: '2026-09-08',
    amount: 64500,
    status: 'Paid',
    consumerNo: '10023456045318',
    bank: 'HBL Kuickpay Online',
    breakdown: [
      { item: 'Tuition Fee (1st Installment)', amount: 57600 },
      { item: 'Semester Registration Fee', amount: 6900 },
    ],
  },
  {
    id: 'VCH-2026-S-0804',
    semester: 'Spring 2026',
    title: 'Full Semester Tuition Fee (BSSE)',
    issueDate: '2026-01-15',
    dueDate: '2026-02-05',
    paidDate: '2026-02-02',
    amount: 121000,
    status: 'Paid',
    consumerNo: '10023456045804',
    bank: 'HBL Branch — Gulshan-e-Iqbal',
    breakdown: [
      { item: 'Tuition Fee (18 Credit Hours)', amount: 112000 },
      { item: 'Lab, Library & Exam Charges', amount: 9000 },
    ],
  },
  {
    id: 'VCH-2025-F-0441',
    semester: 'Fall 2025',
    title: 'Full Semester Tuition Fee (BSSE)',
    issueDate: '2025-08-18',
    dueDate: '2025-09-10',
    paidDate: '2025-09-04',
    amount: 118500,
    status: 'Paid',
    consumerNo: '10023456045441',
    bank: '1Link Mobile Banking',
    breakdown: [
      { item: 'Tuition Fee (18 Credit Hours)', amount: 110000 },
      { item: 'Lab, Library & Exam Charges', amount: 8500 },
    ],
  },
];

export const INITIAL_TICKETS = [
  {
    id: 'S3-2026-1482',
    subject: 'Attendance correction request for CSC-308 (Nov 02)',
    department: 'Computer Science Dept',
    category: 'Attendance',
    status: 'Open',
    priority: 'High',
    createdAt: '2026-12-20',
    updatedAt: '2026-12-22',
    description:
      'I attended the CSC-308 lecture on November 2, 2026 in Room C-102 but was marked absent due to late roster update.',
  },
  {
    id: 'S3-2026-1399',
    subject: 'Official Enrollment Verification Letter for Internship',
    department: 'Office of the Registrar',
    category: 'Documents',
    status: 'In Progress',
    priority: 'Medium',
    createdAt: '2026-12-14',
    updatedAt: '2026-12-19',
    description:
      'Requesting a stamped bonafide student certificate confirming active Fall 2026 enrollment in BSSE Semester 5.',
  },
  {
    id: 'S3-2026-1204',
    subject: 'UITU Eduroam / Campus Wi-Fi password reset',
    department: 'IT Support Helpdesk',
    category: 'IT & Portal',
    status: 'Resolved',
    priority: 'Low',
    createdAt: '2026-11-28',
    updatedAt: '2026-11-29',
    description: 'Domain password reset completed. Access restored across campus labs and S3 portal.',
  },
];

export const ANNOUNCEMENTS = [
  {
    id: 'ann-1',
    title: 'CSE-301 Lab 10 Submission Deadline',
    source: 'Department of Computer Science',
    date: 'Dec 26, 2026',
    tag: 'Academic',
    body: 'Submit your AI-developed UITU Student Portal GUI codebase, UI screenshots, Gen-AI tool name, and feature description via Google Classroom.',
  },
  {
    id: 'ann-2',
    title: 'Fall 2026 Final Exam Attendance Policy Reminder',
    source: 'Office of the Controller of Examinations',
    date: 'Dec 22, 2026',
    tag: 'Exam Notice',
    body: 'Students must maintain at least 75% attendance in each registered theory and lab course to qualify for Fall 2026 final examinations.',
  },
  {
    id: 'ann-3',
    title: 'Fall 2026 2nd Installment Fee Due Date',
    source: 'Accounts & Finance Office',
    date: 'Dec 18, 2026',
    tag: 'Finance',
    body: 'Tuition installment challans are payable through any HBL branch, 1Link app, or Kuickpay without late surcharge until January 10, 2027.',
  },
  {
    id: 'ann-4',
    title: 'UITU Annual Tech Fest & FYP Showcase Registrations',
    source: 'Student Affairs',
    date: 'Dec 12, 2026',
    tag: 'Campus Life',
    body: 'Student societies and project teams are invited to register prototypes for the Spring 2027 Exhibition before January 20.',
  },
];

export const INITIAL_NOTIFICATIONS = [
  {
    id: 'n1',
    title: 'Attendance Alert: CSC-308 at 72.2%',
    desc: 'You are below the 75% threshold. Attend the next 2 consecutive classes to regain eligibility.',
    time: '2 hours ago',
    unread: true,
    target: 'attendance',
  },
  {
    id: 'n2',
    title: 'Fee Voucher Pending: Rs. 64,500',
    desc: 'Fall 2026 2nd Installment due on January 10, 2027 via HBL / 1Link / Kuickpay.',
    time: '1 day ago',
    unread: true,
    target: 'fees',
  },
  {
    id: 'n3',
    title: 'S3 Ticket #S3-2026-1399 Updated',
    desc: 'Registrar office marked your enrollment verification letter as In Progress.',
    time: '3 days ago',
    unread: true,
    target: 'support',
  },
  {
    id: 'n4',
    title: 'Welcome to UITU AI Academic Advisor',
    desc: 'Ask about your 75% attendance margin, target CGPA math, timetable, or campus contacts.',
    time: '5 days ago',
    unread: false,
    target: 'ai-advisor',
  },
];

export const CAMPUS_QUICK_HELP = {
  faqs: [
    {
      id: 'faq-att',
      category: 'Attendance Policy',
      question: 'What is the minimum attendance required to sit in UITU final exams?',
      answer:
        'UIT University enforces a mandatory 75% minimum attendance requirement in each theory and lab course. Falling below 75% may result in being barred from final examinations unless condoned by the competent authority on documented medical grounds.',
    },
    {
      id: 'faq-gpa',
      category: 'Grading & Probation',
      question: 'How is Dean’s List eligibility and academic probation determined?',
      answer:
        'Students maintaining a semester GPA (SGPA) of 3.50 or above with no failing grades and a full course load qualify for the Dean’s Honor List. A CGPA below 2.00 places a student on Academic Warning/Probation with reduced credit limit until recovered.',
    },
    {
      id: 'faq-fee',
      category: 'Fee & Scholarships',
      question: 'How can I pay my UITU fee challan online?',
      answer:
        'Open Fee Ledger → click "View Challan" on your pending voucher → copy the 14-digit 1Link/Kuickpay Consumer Number. Pay directly via HBL Mobile, JazzCash, EasyPaisa, or any 1Link-enabled banking app under Bill Payment → Kuickpay.',
    },
    {
      id: 'faq-tr',
      category: 'Official Transcripts',
      question: 'How do I request an official stamped transcript or bonafide letter?',
      answer:
        'The Student Portal displays your provisional transcript anytime. For an official stamped transcript or verification letter, submit a ticket on the S3 Support System under "Office of the Registrar" with your Roll No. and purpose.',
    },
    {
      id: 'faq-s3',
      category: 'S3 & Portal Access',
      question: 'What should I do if I forget my eDU-Board or S3 domain password?',
      answer:
        'Submit an in-person request with your Student ID Card at the IT Support Helpdesk (Ground Floor, Block A) or email ithelpdesk@uitu.edu.pk from your registered personal email address.',
    },
    {
      id: 'faq-campus',
      category: 'Campus Services',
      question: 'What are the UITU Central Library and Campus Shuttle timings?',
      answer:
        'The Central Library operates Monday–Friday from 08:30 AM to 05:30 PM (extended hours during exams). Campus shuttle buses run morning pick-up routes starting 07:00 AM and afternoon departures at 01:30 PM and 05:10 PM.',
    },
    {
      id: 'faq-wifi',
      category: 'S3 & Portal Access',
      question: 'How do I connect to campus Wi-Fi and computer labs?',
      answer:
        'Connect to the "UITU-Student" Wi-Fi network using your S3 domain username and password. Lab workstations in CS Labs 01–04 use the same domain login credentials.',
    },
    {
      id: 'faq-schol',
      category: 'Fee & Scholarships',
      question: 'Are merit scholarships automatically renewed each semester?',
      answer:
        'Yes, merit scholarships are renewed each semester provided the student maintains the required minimum CGPA (typically ≥3.50 for full/partial merit tiers) with no failed courses or disciplinary holds.',
    },
  ],
  offices: [
    {
      name: 'Office of the Registrar',
      location: 'Block A, Ground Floor, Room G-02',
      hours: 'Mon–Fri · 09:00 AM – 04:30 PM',
      email: 'registrar@uitu.edu.pk',
      ext: 'Ext. 102',
    },
    {
      name: 'Controller of Examinations',
      location: 'Block A, 1st Floor, Room 110',
      hours: 'Mon–Fri · 09:00 AM – 04:00 PM',
      email: 'exams@uitu.edu.pk',
      ext: 'Ext. 118',
    },
    {
      name: 'Accounts & Finance Office',
      location: 'Block A, Ground Floor, Window 1–3',
      hours: 'Mon–Fri · 09:00 AM – 03:30 PM',
      email: 'accounts@uitu.edu.pk',
      ext: 'Ext. 105',
    },
    {
      name: 'Department of Computer Science',
      location: 'Block B, 2nd Floor, Room 214',
      hours: 'Mon–Fri · 08:30 AM – 04:30 PM',
      email: 'cs.dept@uitu.edu.pk',
      ext: 'Ext. 214',
    },
    {
      name: 'IT Support Helpdesk (eDU-Board & S3)',
      location: 'Block A, Ground Floor, IT Cell',
      hours: 'Mon–Fri · 08:30 AM – 05:00 PM',
      email: 'ithelpdesk@uitu.edu.pk',
      ext: 'Ext. 130',
    },
    {
      name: 'Central Library',
      location: 'Block C, 1st Floor',
      hours: 'Mon–Fri · 08:30 AM – 05:30 PM',
      email: 'library@uitu.edu.pk',
      ext: 'Ext. 145',
    },
  ],
};

export const ADVISOR_QUICK_PROMPTS = [
  'Am I safe on 75% attendance?',
  'What SGPA do I need for 3.70 CGPA?',
  "Show today's classes & rooms",
  'Do I have any pending fee challan?',
  'How do I request an official transcript?',
  'CS Department & Registrar office hours',
];

export const INITIAL_CHAT_MESSAGE = {
  id: 'welcome-bot',
  role: 'bot',
  timestamp: 'Just now',
  text:
    "Assalam-o-Alaikum, Muhammad Bilal! I'm your UITU AI Academic Advisor & Campus Quick Help assistant.\n\nI can read your live portal records (attendance, CGPA, timetable, fee vouchers, and S3 tickets) and answer campus policy questions. Try one of the quick prompts below or ask anything in plain English!",
  cards: [
    { label: 'Current CGPA', value: '3.58 / 4.00', note: '72 credits earned' },
    { label: 'Attendance Watch', value: '1 Alert (<75%)', note: 'CSC-308 at 72.2%' },
    { label: 'Pending Dues', value: 'Rs. 64,500', note: 'Due Jan 10, 2027' },
  ],
  actions: [
    { label: 'Check Attendance', target: 'attendance' },
    { label: 'Open Fee Challan', target: 'fees' },
  ],
};
