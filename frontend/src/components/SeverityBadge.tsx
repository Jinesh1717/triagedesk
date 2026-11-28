import React from 'react';
import { SeverityLevel } from '../types';

interface Props {
  severity?: SeverityLevel | string;
  size?: 'sm' | 'md' | 'lg';
}

export const SeverityBadge: React.FC<Props> = ({ severity = 'Info', size = 'md' }) => {
  const sev = (severity.charAt(0).toUpperCase() + severity.slice(1).toLowerCase()) as SeverityLevel;

  const colorMap: Record<SeverityLevel, { text: string; bg: string; border: string }> = {
    Critical: { text: 'var(--sev-critical)', bg: 'var(--sev-critical-bg)', border: 'var(--sev-critical-border)' },
    High: { text: 'var(--sev-high)', bg: 'var(--sev-high-bg)', border: 'var(--sev-high-border)' },
    Medium: { text: 'var(--sev-medium)', bg: 'var(--sev-medium-bg)', border: 'var(--sev-medium-border)' },
    Low: { text: 'var(--sev-low)', bg: 'var(--sev-low-bg)', border: 'var(--sev-low-border)' },
    Info: { text: 'var(--sev-info)', bg: 'var(--sev-info-bg)', border: 'var(--sev-info-border)' },
  };

  const style = colorMap[sev] || colorMap.Info;
  const padding = size === 'sm' ? '2px 6px' : size === 'lg' ? '6px 14px' : '3px 10px';
  const fontSize = size === 'sm' ? '11px' : size === 'lg' ? '13px' : '12px';

  return (
    <span
      style={{
        display: 'inline-flex',
        alignItems: 'center',
        gap: '4px',
        padding,
        fontSize,
        fontWeight: 600,
        borderRadius: '4px',
        color: style.text,
        backgroundColor: style.bg,
        border: `1px solid ${style.border}`,
        letterSpacing: '0.01em',
        lineHeight: 1.2,
      }}
    >
      <span
        style={{
          width: '6px',
          height: '6px',
          borderRadius: '50%',
          backgroundColor: style.text,
        }}
      />
      {sev}
    </span>
  );
};
