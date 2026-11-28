import React from 'react';

interface Props {
  score: number;
  showLabel?: boolean;
}

export const RiskScoreGauge: React.FC<Props> = ({ score, showLabel = true }) => {
  const clamped = Math.max(0, Math.min(100, Math.round(score)));

  let color = 'var(--sev-info)';
  let bg = 'var(--sev-info-bg)';
  if (clamped >= 85) {
    color = 'var(--sev-critical)';
    bg = 'var(--sev-critical-bg)';
  } else if (clamped >= 65) {
    color = 'var(--sev-high)';
    bg = 'var(--sev-high-bg)';
  } else if (clamped >= 40) {
    color = 'var(--sev-medium)';
    bg = 'var(--sev-medium-bg)';
  } else if (clamped >= 15) {
    color = 'var(--sev-low)';
    bg = 'var(--sev-low-bg)';
  }

  return (
    <div style={{ display: 'inline-flex', alignItems: 'center', gap: '8px' }}>
      <div
        style={{
          width: '64px',
          height: '6px',
          backgroundColor: 'var(--border-color)',
          borderRadius: '3px',
          overflow: 'hidden',
        }}
      >
        <div
          style={{
            width: `${clamped}%`,
            height: '100%',
            backgroundColor: color,
            borderRadius: '3px',
            transition: 'width 0.3s ease',
          }}
        />
      </div>
      {showLabel && (
        <span
          className="tabular-nums"
          style={{
            fontSize: '12px',
            fontWeight: 700,
            color,
            backgroundColor: bg,
            padding: '2px 6px',
            borderRadius: '4px',
            border: `1px solid ${color}33`,
          }}
        >
          {clamped}/100
        </span>
      )}
    </div>
  );
};
