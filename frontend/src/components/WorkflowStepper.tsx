import React from 'react';
import { WorkflowState } from '../types';
import { CheckCircle2, Circle, AlertCircle, RefreshCw } from 'lucide-react';

interface Props {
  currentState: WorkflowState | string;
  isDegraded?: boolean;
}

const STEPS: { key: WorkflowState; label: string }[] = [
  { key: 'RECEIVED', label: 'Received' },
  { key: 'PARSING', label: 'Parsing' },
  { key: 'ANALYSED', label: 'Analysed' },
  { key: 'CLASSIFIED', label: 'Classified' },
  { key: 'PRIORITISED', label: 'Prioritised' },
  { key: 'REPORT_DRAFTED', label: 'Drafted' },
  { key: 'AWAITING_ANALYST_REVIEW', label: 'Review' },
  { key: 'APPROVED', label: 'Approved' },
];

export const WorkflowStepper: React.FC<Props> = ({ currentState, isDegraded }) => {
  const isRejected = currentState === 'REJECTED';
  const isFailed = currentState === 'FAILED';
  const isRetrying = currentState === 'RETRYING';

  // Determine active index
  let activeIndex = STEPS.findIndex((s) => s.key === currentState);
  if (isRejected || isFailed) {
    activeIndex = STEPS.length - 1;
  } else if (activeIndex === -1) {
    activeIndex = 0;
  }

  return (
    <div
      style={{
        display: 'flex',
        alignItems: 'center',
        padding: '12px 16px',
        backgroundColor: 'var(--bg-surface)',
        border: '1px solid var(--border-color)',
        borderRadius: '8px',
        overflowX: 'auto',
      }}
    >
      {STEPS.map((step, idx) => {
        const isPassed = idx < activeIndex;
        const isCurrent = idx === activeIndex;

        let icon = <Circle size={15} color="var(--border-strong)" />;
        let textColor = 'var(--text-muted)';
        let fontW = 500;

        if (isPassed) {
          icon = <CheckCircle2 size={16} color="var(--sev-low)" />;
          textColor = 'var(--text-main)';
          fontW = 600;
        } else if (isCurrent) {
          if (isFailed || isRejected) {
            icon = <AlertCircle size={16} color="var(--sev-critical)" />;
            textColor = 'var(--sev-critical)';
          } else if (isRetrying) {
            icon = <RefreshCw size={16} color="var(--sev-high)" className="animate-spin" />;
            textColor = 'var(--sev-high)';
          } else {
            icon = <div style={{ width: '10px', height: '10px', borderRadius: '50%', backgroundColor: 'var(--accent-steel)' }} />;
            textColor = 'var(--primary-navy)';
          }
          fontW = 700;
        }

        return (
          <React.Fragment key={step.key}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '6px', whiteSpace: 'nowrap' }}>
              {icon}
              <span style={{ fontSize: '12px', fontWeight: fontW, color: textColor }}>
                {step.label}
              </span>
            </div>
            {idx < STEPS.length - 1 && (
              <div
                style={{
                  flex: '1 1 20px',
                  minWidth: '16px',
                  height: '2px',
                  backgroundColor: isPassed ? 'var(--sev-low)' : 'var(--border-color)',
                  margin: '0 8px',
                }}
              />
            )}
          </React.Fragment>
        );
      })}
      {isDegraded && (
        <span
          style={{
            marginLeft: '12px',
            fontSize: '11px',
            fontWeight: 600,
            padding: '2px 8px',
            backgroundColor: 'var(--sev-high-bg)',
            color: 'var(--sev-high)',
            border: '1px solid var(--sev-high-border)',
            borderRadius: '4px',
          }}
        >
          Degraded Mode
        </span>
      )}
    </div>
  );
};
