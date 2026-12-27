import React from 'react';

export function UituLogo({ light = false, subtitle = 'eDU-Board Student Portal' }) {
  return (
    <div style={{ display: 'flex', alignItems: 'center', gap: 11 }}>
      <svg
        width="40"
        height="40"
        viewBox="0 0 48 48"
        fill="none"
        xmlns="http://www.w3.org/2000/svg"
        aria-label="UIT University Crest"
        style={{ flexShrink: 0 }}
      >
        <path
          d="M24 3L6 10.5V23.2C6 33.8 13.7 42.3 24 45C34.3 42.3 42 33.8 42 23.2V10.5L24 3Z"
          fill={light ? '#FFFFFF' : '#0B2C5D'}
          stroke="#D4A017"
          strokeWidth="2.6"
        />
        <path
          d="M24 7.8L10.5 13.4V23C10.5 31.1 16.4 37.9 24 40.2C31.6 37.9 37.5 31.1 37.5 23V13.4L24 7.8Z"
          fill={light ? '#0B2C5D' : '#164488'}
        />
        <path
          d="M15.5 19.5L24 15L32.5 19.5L24 24L15.5 19.5Z"
          fill="#D4A017"
        />
        <path
          d="M18.5 21.8V26.4C18.5 28.4 20.9 30 24 30C27.1 30 29.5 28.4 29.5 26.4V21.8L24 24.8L18.5 21.8Z"
          fill="#FFFFFF"
        />
        <path d="M32 20V27.5" stroke="#FDE68A" strokeWidth="1.8" strokeLinecap="round" />
        <text
          x="24"
          y="36.2"
          textAnchor="middle"
          fill="#FDE68A"
          fontSize="6.2"
          fontWeight="800"
          fontFamily="Plus Jakarta Sans, Inter, sans-serif"
          letterSpacing="0.8"
        >
          UITU
        </text>
      </svg>
      <div style={{ lineHeight: 1.15 }}>
        <div
          style={{
            fontFamily: "'Plus Jakarta Sans', sans-serif",
            fontWeight: 800,
            fontSize: '0.98rem',
            color: light ? '#FFFFFF' : '#0B2C5D',
            letterSpacing: '-0.01em',
          }}
        >
          UIT University
        </div>
        <div
          style={{
            fontSize: '0.7rem',
            fontWeight: 600,
            color: light ? 'rgba(255,255,255,0.72)' : '#64748B',
            marginTop: 2,
          }}
        >
          {subtitle}
        </div>
      </div>
    </div>
  );
}
