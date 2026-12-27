// Pure deterministic, context-aware UITU AI Academic Advisor engine.
// Reads live portal state (student, courses, attendance, timetable, transcript, fees, tickets, campusHelp)
// to generate grounded, accurate advice with structured cards and deep-link navigation actions.

export function calcAttendanceStats(attended, total) {
  const pct = total > 0 ? (attended / total) * 100 : 100;
  if (pct >= 75) {
    const safeAbsences = Math.floor(attended / 0.75 - total);
    return {
      pct: Number(pct.toFixed(1)),
      status: pct < 80 ? 'warning' : 'safe',
      safeAbsences: Math.max(0, safeAbsences),
      classesNeeded: 0,
    };
  }
  const classesNeeded = Math.ceil((0.75 * total - attended) / 0.25);
  return {
    pct: Number(pct.toFixed(1)),
    status: 'danger',
    safeAbsences: 0,
    classesNeeded: Math.max(1, classesNeeded),
  };
}

function getCurrentDayName() {
  const names = ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'];
  return names[new Date().getDay()];
}

export function generateAdvisorResponse(rawQuery, portalState) {
  const query = (rawQuery || '').trim();
  const q = query.toLowerCase();
  const { student, courses, attendance, timetable, fees, tickets, campusHelp } = portalState;
  const totalCredits = courses.reduce((sum, c) => sum + c.credits, 0);

  // 1. Specific course code detection
  const matchedCourse = courses.find(
    (c) =>
      q.includes(c.code.toLowerCase()) ||
      q.includes(c.code.replace('-', '').toLowerCase()) ||
      (c.code === 'CSE-301' && q.includes('software construction')) ||
      (c.code === 'CSC-308' && (q.includes('database') || q.includes('dbms'))) ||
      (c.code === 'CSC-305' && q.includes('algorithm')) ||
      (c.code === 'CSC-302' && q.includes('operating system'))
  );

  // 2. Attendance queries
  if (
    q.includes('attendance') ||
    q.includes('75%') ||
    q.includes('75') ||
    q.includes('bunk') ||
    q.includes('miss') ||
    q.includes('absent') ||
    q.includes('short') ||
    q.includes('eligible')
  ) {
    if (matchedCourse) {
      const rec = attendance[matchedCourse.code];
      if (rec) {
        const stats = calcAttendanceStats(rec.attended, rec.total);
        const advice =
          stats.status === 'danger'
            ? `You are below UITU's 75% exam eligibility requirement. Attend the next ${stats.classesNeeded} consecutive class${stats.classesNeeded > 1 ? 'es' : ''} without missing to reach 75%.`
            : `You meet the 75% threshold and can safely miss up to ${stats.safeAbsences} more class${stats.safeAbsences !== 1 ? 'es' : ''}.`;
        return {
          text: `Here is your live attendance status for ${matchedCourse.code} — ${matchedCourse.title}:\n\n${advice}`,
          cards: [
            { label: 'Current Percentage', value: `${stats.pct}%`, note: `${rec.attended} of ${rec.total} attended` },
            {
              label: stats.status === 'danger' ? 'Classes Needed' : 'Safe Margin',
              value: stats.status === 'danger' ? `${stats.classesNeeded} consecutive` : `${stats.safeAbsences} absences`,
              note: stats.status === 'danger' ? 'To reach 75.0%' : 'Before dropping <75%',
            },
          ],
          actions: [
            { label: 'View Session Log', target: 'attendance' },
            { label: 'Raise S3 Correction', target: 'support' },
          ],
          suggestions: ['Am I safe on 75% attendance?', 'Show CS Department contact'],
        };
      }
    }

    const summary = courses
      .map((c) => {
        const rec = attendance[c.code];
        if (!rec) return null;
        return { course: c, rec, ...calcAttendanceStats(rec.attended, rec.total) };
      })
      .filter(Boolean);

    const shortList = summary.filter((s) => s.status === 'danger');
    const warnList = summary.filter((s) => s.status === 'warning');

    const lines = summary.map((s) => {
      if (s.status === 'danger') {
        return `• ${s.course.code}: ${s.pct}% (${s.rec.attended}/${s.rec.total}) — ALERT: attend next ${s.classesNeeded} consecutive classes`;
      }
      if (s.status === 'warning') {
        return `• ${s.course.code}: ${s.pct}% (${s.rec.attended}/${s.rec.total}) — WATCH: ${s.safeAbsences} safe absence left`;
      }
      return `• ${s.course.code}: ${s.pct}% (${s.rec.attended}/${s.rec.total}) — Safe (${s.safeAbsences} safe absences)`;
    });

    const headline =
      shortList.length > 0
        ? `Heads up, ${student.name.split(' ')[0]}! You have ${shortList.length} course below UITU's 75% attendance requirement (${shortList.map((x) => x.course.code).join(', ')})${warnList.length ? ` and ${warnList.length} near the threshold (${warnList.map((x) => x.course.code).join(', ')})` : ''}.`
        : `Great news! All your registered courses are currently at or above UITU's 75% attendance requirement.`;

    return {
      text: `${headline}\n\n${lines.join('\n')}\n\nFormula used: safe absences = floor(attended / 0.75 − total); recovery classes = ceil((0.75 × total − attended) / 0.25).`,
      cards: [
        {
          label: 'Below 75% (Alert)',
          value: `${shortList.length} Course${shortList.length === 1 ? '' : 's'}`,
          note: shortList.map((x) => x.course.code).join(', ') || 'None',
        },
        {
          label: 'Near 75% (Watch)',
          value: `${warnList.length} Course${warnList.length === 1 ? '' : 's'}`,
          note: warnList.map((x) => x.course.code).join(', ') || 'None',
        },
        {
          label: 'Safe Courses (≥80%)',
          value: `${summary.length - shortList.length - warnList.length}`,
          note: 'Exam eligible',
        },
      ],
      actions: [
        { label: 'Open Attendance Tracker', target: 'attendance' },
        { label: 'Open S3 Support', target: 'support' },
      ],
      suggestions: ['What SGPA do I need for 3.70 CGPA?', 'Show my timetable'],
    };
  }

  // 3. GPA / CGPA Target Solver
  if (
    q.includes('gpa') ||
    q.includes('cgpa') ||
    q.includes('grade') ||
    q.includes('dean') ||
    q.includes('probation') ||
    q.includes('target')
  ) {
    const match = query.match(/([0-3]\.\d{1,2}|4\.00?)/);
    const targetCgpa = match ? parseFloat(match[1]) : 3.7;
    const completed = student.completedCredits;
    const currentPoints = student.cgpa * completed;
    const requiredTotalPoints = targetCgpa * (completed + totalCredits);
    const requiredSgpa = (requiredTotalPoints - currentPoints) / totalCredits;
    const maxPossibleCgpa = (currentPoints + 4.0 * totalCredits) / (completed + totalCredits);

    let verdict = '';
    if (targetCgpa <= student.cgpa) {
      verdict = `You have already surpassed ${targetCgpa.toFixed(2)} CGPA (current: ${student.cgpa.toFixed(2)}). To keep it above ${targetCgpa.toFixed(2)}, aim for at least a ${Math.max(2.0, requiredSgpa).toFixed(2)} SGPA this semester.`;
    } else if (requiredSgpa <= 4.0) {
      verdict = `Yes — ${targetCgpa.toFixed(2)} CGPA is achievable in ${student.currentTerm}! You need a semester GPA (SGPA) of ${requiredSgpa.toFixed(2)} across your ${totalCredits} registered credit hours (mostly A/A- grades).`;
    } else {
      verdict = `Reaching ${targetCgpa.toFixed(2)} in one semester requires a ${requiredSgpa.toFixed(2)} SGPA, which exceeds 4.00. With a perfect 4.00 this term, your maximum possible CGPA will be ${maxPossibleCgpa.toFixed(2)} — plan ${targetCgpa.toFixed(2)} over the next 2–3 semesters.`;
    }

    return {
      text: `Live CGPA Simulation (${student.currentTerm}):\n\n${verdict}\n\nNote: Dean's Honor List at UITU requires SGPA ≥ 3.50 with no failing grades. Minimum standing requires CGPA ≥ 2.00.`,
      cards: [
        { label: 'Current CGPA', value: student.cgpa.toFixed(2), note: `${completed} completed credits` },
        { label: 'Target CGPA', value: targetCgpa.toFixed(2), note: `With +${totalCredits} credits` },
        {
          label: 'Required SGPA',
          value: requiredSgpa > 4 ? `${requiredSgpa.toFixed(2)} (Max 4.0)` : Math.max(0, requiredSgpa).toFixed(2),
          note: `Max possible: ${maxPossibleCgpa.toFixed(2)}`,
        },
      ],
      actions: [
        { label: 'View Provisional Transcript', target: 'transcript' },
        { label: 'Open Courses', target: 'courses' },
      ],
      suggestions: ['What SGPA do I need for 3.65 CGPA?', 'Am I safe on 75% attendance?'],
    };
  }

  // 4. Timetable & Schedule Lookup
  if (
    q.includes('timetable') ||
    q.includes('schedule') ||
    q.includes('class') ||
    q.includes('today') ||
    q.includes('tomorrow') ||
    q.includes('room') ||
    q.includes('lab') ||
    ['monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday'].some((d) =>
      q.includes(d)
    )
  ) {
    const weekdays = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday'];
    let day = weekdays.find((d) => q.includes(d.toLowerCase()));
    let label = day;

    if (!day && q.includes('tomorrow')) {
      const idx = (new Date().getDay() + 1) % 7;
      const tmr = ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'][idx];
      day = weekdays.includes(tmr) ? tmr : 'Monday';
      label = weekdays.includes(tmr) ? `Tomorrow (${day})` : `Next class day (${day})`;
    } else if (!day && q.includes('today')) {
      const today = getCurrentDayName();
      day = weekdays.includes(today) ? today : 'Monday';
      label = weekdays.includes(today) ? `Today (${day})` : `No weekend classes — Monday preview`;
    } else if (!day && matchedCourse) {
      return {
        text: `${matchedCourse.code} — ${matchedCourse.title}\n• Schedule: ${matchedCourse.schedule}\n• Room: ${matchedCourse.room}\n• Instructor: ${matchedCourse.faculty}\n• Credit Hours: ${matchedCourse.credits} (${matchedCourse.type})`,
        cards: [
          { label: 'Venue', value: matchedCourse.room, note: matchedCourse.type },
          { label: 'Faculty', value: matchedCourse.faculty, note: `Section ${matchedCourse.section}` },
        ],
        actions: [{ label: 'Open Full Timetable', target: 'timetable' }],
        suggestions: [`What is my attendance in ${matchedCourse.code}?`, 'Do I have any pending fee challan?'],
      };
    } else if (!day) {
      const today = getCurrentDayName();
      day = weekdays.includes(today) ? today : 'Monday';
      label = weekdays.includes(today) ? `Today (${day})` : `Monday (Weekend Today)`;
    }

    const slots = timetable[day] || [];
    const textLines = slots.map((s) => `• ${s.time}: ${s.code} ${s.title} — ${s.room} (${s.faculty})`);

    return {
      text: `Schedule for ${label}:\n\n${textLines.join('\n')}`,
      cards: slots.map((s) => ({
        label: s.time,
        value: `${s.code} · ${s.room}`,
        note: s.title,
      })),
      actions: [{ label: 'View Weekly Timetable', target: 'timetable' }],
      suggestions: ['Am I safe on 75% attendance?', 'Show Friday lab schedule'],
    };
  }

  // 5. Fee & Challan queries
  if (
    q.includes('fee') ||
    q.includes('challan') ||
    q.includes('voucher') ||
    q.includes('dues') ||
    q.includes('pay') ||
    q.includes('kuickpay') ||
    q.includes('1link') ||
    q.includes('installment')
  ) {
    const pending = fees.filter((v) => v.status === 'Pending');
    const totalPending = pending.reduce((sum, v) => sum + v.amount, 0);
    if (pending.length === 0) {
      return {
        text: 'All your UITU tuition fee vouchers are Paid with zero outstanding dues.',
        cards: [{ label: 'Pending Balance', value: 'Rs. 0', note: 'Account clear' }],
        actions: [{ label: 'Open Fee Ledger', target: 'fees' }],
        suggestions: ['Show transcript', 'Scholarship policy'],
      };
    }
    const v = pending[0];
    return {
      text: `You have ${pending.length} pending voucher totaling Rs. ${totalPending.toLocaleString()}.\n\n• Voucher: ${v.id} (${v.title})\n• Due Date: ${v.dueDate}\n• 1Link / Kuickpay Consumer No.: ${v.consumerNo}\n• Payment Channels: HBL Branches, HBL Mobile, JazzCash, EasyPaisa, or any 1Link app.`,
      cards: [
        { label: 'Amount Due', value: `Rs. ${v.amount.toLocaleString()}`, note: v.status },
        { label: 'Due Date', value: v.dueDate, note: 'Pay before deadline' },
        { label: 'Consumer ID', value: v.consumerNo, note: '1Link / Kuickpay' },
      ],
      actions: [{ label: 'View & Print Challan', target: 'fees' }],
      suggestions: ['Are merit scholarships renewed automatically?', 'Accounts office hours'],
    };
  }

  // 6. Transcript, S3 Support & Password Help
  if (
    q.includes('transcript') ||
    q.includes('bonafide') ||
    q.includes('certificate') ||
    q.includes('ticket') ||
    q.includes('s3') ||
    q.includes('support') ||
    q.includes('password') ||
    q.includes('wifi') ||
    q.includes('eduroam')
  ) {
    const openTickets = tickets.filter((t) => t.status !== 'Resolved').length;
    if (q.includes('password') || q.includes('wifi') || q.includes('eduroam')) {
      return {
        text: 'For UITU portal, S3, or "UITU-Student" Wi-Fi access:\n\n• Login using your S3 domain username and password.\n• If locked out, visit the IT Support Helpdesk (Block A, Ground Floor, IT Cell, Mon–Fri 08:30 AM – 05:00 PM) with your Student ID Card or email ithelpdesk@uitu.edu.pk.',
        cards: [
          { label: 'IT Helpdesk', value: 'Ext. 130', note: 'Block A, Ground Floor' },
          { label: 'Email', value: 'ithelpdesk@uitu.edu.pk', note: 'Mon–Fri 8:30–5:00' },
        ],
        actions: [{ label: 'Open S3 Support', target: 'support' }],
        suggestions: ['How do I request an official transcript?', 'Show Registrar hours'],
      };
    }
    return {
      text: `You currently have ${openTickets} active S3 support ticket(s).\n\n• Provisional Transcript: Always available under Transcripts in this portal.\n• Official Stamped Transcript / Bonafide Letter: Open S3 Support → Compose New Ticket → choose "Office of the Registrar" → include your Roll No. (${student.rollNo}) and purpose.`,
      cards: [
        { label: 'Active S3 Tickets', value: `${openTickets}`, note: `${tickets.length} total tickets` },
        { label: 'Registrar Office', value: 'Block A, G-02', note: 'Ext. 102' },
      ],
      actions: [
        { label: 'Open Transcript', target: 'transcript' },
        { label: 'Compose S3 Ticket', target: 'support' },
      ],
      suggestions: ['Do I have any pending fee challan?', 'Show campus office timings'],
    };
  }

  // 7. Course Info / Prerequisites / Electives
  if (
    matchedCourse ||
    q.includes('course') ||
    q.includes('elective') ||
    q.includes('register') ||
    q.includes('drop') ||
    q.includes('credit') ||
    q.includes('prereq')
  ) {
    if (matchedCourse) {
      return {
        text: `${matchedCourse.code} — ${matchedCourse.title}\n\n${matchedCourse.description}\n\n• Prerequisite: ${matchedCourse.prerequisite}\n• Instructor: ${matchedCourse.faculty}\n• Venue: ${matchedCourse.room} (${matchedCourse.schedule})`,
        cards: [
          { label: 'Credits', value: `${matchedCourse.credits} CH`, note: matchedCourse.type },
          { label: 'Prerequisite', value: matchedCourse.prerequisite, note: 'Degree roadmap' },
        ],
        actions: [{ label: 'Open Courses', target: 'courses' }],
        suggestions: [`What is my attendance in ${matchedCourse.code}?`, 'Am I safe on 75% attendance?'],
      };
    }
    return {
      text: `You are currently enrolled in ${courses.length} courses (${totalCredits} credit hours out of the 18-credit semester cap). You can add an available elective or drop a course directly in the Courses & Registration module.`,
      cards: [
        { label: 'Registered Load', value: `${totalCredits} / 18 CH`, note: `${courses.length} courses` },
        { label: 'Degree Progress', value: `${student.completedCredits}/${student.totalDegreeCredits}`, note: 'Credits completed' },
      ],
      actions: [{ label: 'Open Add / Drop', target: 'courses' }],
      suggestions: ['What SGPA do I need for 3.70 CGPA?', 'Am I safe on 75% attendance?'],
    };
  }

  // 8. Campus Quick Help (Offices / Contacts / Library / Shuttle / Scholarship)
  if (
    q.includes('office') ||
    q.includes('contact') ||
    q.includes('registrar') ||
    q.includes('exam') ||
    q.includes('account') ||
    q.includes('library') ||
    q.includes('shuttle') ||
    q.includes('bus') ||
    q.includes('scholarship') ||
    q.includes('hour') ||
    q.includes('timing') ||
    q.includes('where') ||
    q.includes('help') ||
    q.includes('cs dept') ||
    q.includes('department')
  ) {
    const matchedFaq = campusHelp.faqs.find((f) => {
      const text = `${f.question} ${f.answer} ${f.category}`.toLowerCase();
      return (
        (q.includes('library') && text.includes('library')) ||
        ((q.includes('shuttle') || q.includes('bus')) && text.includes('shuttle')) ||
        (q.includes('scholarship') && text.includes('scholarship')) ||
        (q.includes('attendance') && text.includes('attendance'))
      );
    });

    const matchedOffices = campusHelp.offices.filter((o) => {
      const n = o.name.toLowerCase();
      return (
        (q.includes('registrar') && n.includes('registrar')) ||
        (q.includes('exam') && n.includes('exam')) ||
        (q.includes('account') && n.includes('account')) ||
        (q.includes('library') && n.includes('library')) ||
        ((q.includes('cs') || q.includes('department')) && n.includes('computer science')) ||
        (q.includes('it') && n.includes('it support'))
      );
    });

    const officesToShow = matchedOffices.length > 0 ? matchedOffices : campusHelp.offices.slice(0, 4);

    return {
      text: matchedFaq
        ? `${matchedFaq.question}\n\n${matchedFaq.answer}\n\nRelevant Campus Offices:`
        : `Here are the key UIT University Campus Office locations, timings, and extensions (ST-13, Block 7, Gulshan-e-Iqbal, Karachi):`,
      cards: officesToShow.map((o) => ({
        label: o.ext,
        value: o.name,
        note: `${o.location} · ${o.hours}`,
      })),
      actions: [{ label: 'Open S3 Support', target: 'support' }],
      suggestions: ['How do I pay my fee online?', 'Show my timetable'],
    };
  }

  // 9. Friendly greetings or fallback
  return {
    text: `I can help you with live academic insights and UIT University Quick Help! Try asking about:\n\n• 75% Attendance safety & recovery classes ("Am I safe on 75% attendance?")\n• Target CGPA calculator ("What SGPA do I need for 3.70 CGPA?")\n• Daily class schedule & rooms ("Show today's classes")\n• Pending fee challan & 1Link Consumer ID\n• S3 tickets, transcripts, Wi-Fi reset, library, shuttle, or office timings`,
    cards: [
      { label: 'Attendance Alerts', value: 'CSC-308 (72.2%)', note: 'Needs 2 classes' },
      { label: 'CGPA Target Tool', value: `Now ${student.cgpa.toFixed(2)}`, note: 'Ask any target GPA' },
    ],
    actions: [
      { label: 'Go to Dashboard', target: 'dashboard' },
      { label: 'Check Attendance', target: 'attendance' },
    ],
    suggestions: [
      'Am I safe on 75% attendance?',
      'What SGPA do I need for 3.70 CGPA?',
      "Show today's classes & rooms",
      'Do I have any pending fee challan?',
    ],
  };
}
