import React from 'react';
import { Clock, MapPin, User, Calendar } from 'lucide-react';
import { usePortal } from '../context/PortalContext';

const WEEKDAYS = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday'];

export function Timetable() {
  const { timetable, student } = usePortal();
  const dayNames = ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'];
  const currentDay = dayNames[new Date().getDay()];

  return (
    <div className="stack-lg">
      <div className="card">
        <div className="card-body flex-between" style={{ flexWrap: 'wrap', gap: 12 }}>
          <div>
            <h2 style={{ fontSize: '1.2rem' }} className="flex-center">
              <Calendar size={20} color="#0B2C5D" />
              Weekly Class Schedule — {student.currentTerm}
            </h2>
            <p className="text-sm text-muted" style={{ marginTop: 3 }}>
              {student.program} · Section {student.section} · {student.campus}
            </p>
          </div>
          <div className="flex-center" style={{ gap: 8 }}>
            <span className="badge badge-navy">Theory Lecture</span>
            <span className="badge badge-gold">Lab Session</span>
          </div>
        </div>
      </div>

      <section className="timetable-grid">
        {WEEKDAYS.map((day) => {
          const slots = timetable[day] || [];
          const isToday = currentDay === day;
          return (
            <div key={day} className={`day-column ${isToday ? 'today' : ''}`}>
              <div className="day-column-header">
                <span>{day}</span>
                {isToday ? (
                  <span
                    style={{
                      background: '#071D40',
                      color: '#FDE68A',
                      fontSize: '0.68rem',
                      padding: '2px 7px',
                      borderRadius: 999,
                    }}
                  >
                    TODAY
                  </span>
                ) : (
                  <span style={{ fontSize: '0.72rem', opacity: 0.8 }}>{slots.length} classes</span>
                )}
              </div>
              <div className="day-slots">
                {slots.length === 0 ? (
                  <div className="text-xs text-muted" style={{ padding: 10, textAlign: 'center' }}>
                    No classes scheduled
                  </div>
                ) : (
                  slots.map((slot) => (
                    <div
                      key={`${day}-${slot.code}-${slot.time}`}
                      className={`slot-card ${slot.type === 'Lab' ? 'lab' : ''}`}
                    >
                      <div className="slot-time flex-center" style={{ gap: 4 }}>
                        <Clock size={12} /> {slot.time}
                      </div>
                      <div className="flex-between" style={{ marginBottom: 3 }}>
                        <span className="code-tag" style={{ fontSize: '0.72rem', padding: '2px 6px' }}>
                          {slot.code}
                        </span>
                        <span className={`badge ${slot.type === 'Lab' ? 'badge-gold' : 'badge-neutral'}`} style={{ fontSize: '0.66rem', padding: '1px 6px' }}>
                          {slot.type}
                        </span>
                      </div>
                      <div className="slot-title">{slot.title}</div>
                      <div className="slot-meta">
                        <span className="flex-center" style={{ gap: 4 }}>
                          <MapPin size={11} /> {slot.room}
                        </span>
                        <span className="flex-center" style={{ gap: 4 }}>
                          <User size={11} /> {slot.faculty}
                        </span>
                      </div>
                    </div>
                  ))
                )}
              </div>
            </div>
          );
        })}
      </section>
    </div>
  );
}
