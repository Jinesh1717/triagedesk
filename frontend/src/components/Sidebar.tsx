import React from 'react';
import {
  ShieldAlert,
  LayoutDashboard,
  Inbox,
  FileText,
  Activity,
  ScrollText,
  Settings,
  ShieldCheck,
} from 'lucide-react';

interface Props {
  currentTab: string;
  onSelectTab: (tab: string) => void;
  openCriticalCount: number;
}

export const Sidebar: React.FC<Props> = ({ currentTab, onSelectTab, openCriticalCount }) => {
  const menuItems = [
    { id: 'dashboard', label: 'Dashboard', icon: LayoutDashboard },
    { id: 'alerts', label: 'Alert Queue', icon: Inbox },
    { id: 'incidents', label: 'Incidents', icon: ShieldAlert, badge: openCriticalCount > 0 ? openCriticalCount : undefined },
    { id: 'tool_logs', label: 'Tool Logs', icon: Activity },
    { id: 'reports', label: 'Reports', icon: ScrollText },
    { id: 'settings', label: 'Settings', icon: Settings },
  ];

  return (
    <aside
      style={{
        width: '230px',
        backgroundColor: 'var(--bg-surface)',
        borderRight: '1px solid var(--border-color)',
        display: 'flex',
        flexDirection: 'column',
        height: '100vh',
        position: 'sticky',
        top: 0,
        userSelect: 'none',
      }}
    >
      {/* Brand Header */}
      <div
        style={{
          padding: '20px 18px',
          borderBottom: '1px solid var(--border-color)',
          display: 'flex',
          alignItems: 'center',
          gap: '10px',
        }}
      >
        <div
          style={{
            width: '32px',
            height: '32px',
            backgroundColor: 'var(--primary-navy)',
            borderRadius: '6px',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            color: '#FFFFFF',
          }}
        >
          <ShieldCheck size={20} />
        </div>
        <div>
          <div style={{ fontSize: '15px', fontWeight: 700, color: 'var(--primary-navy)', letterSpacing: '-0.01em' }}>
            TriageDesk
          </div>
          <div style={{ fontSize: '11px', color: 'var(--text-secondary)' }}>
            Cyber Incident Triage (AG-08)
          </div>
        </div>
      </div>

      {/* Nav List */}
      <nav style={{ padding: '12px 8px', flex: 1, display: 'flex', flexDirection: 'column', gap: '4px' }}>
        {menuItems.map((item) => {
          const Icon = item.icon;
          const isActive = currentTab === item.id;
          return (
            <button
              key={item.id}
              onClick={() => onSelectTab(item.id)}
              style={{
                display: 'flex',
                alignItems: 'center',
                gap: '10px',
                padding: '10px 12px',
                borderRadius: '6px',
                border: 'none',
                backgroundColor: isActive ? 'var(--bg-app)' : 'transparent',
                color: isActive ? 'var(--primary-navy)' : 'var(--text-secondary)',
                fontWeight: isActive ? 600 : 500,
                fontSize: '13px',
                textAlign: 'left',
                width: '100%',
                transition: 'background-color 0.15s ease',
              }}
              onMouseEnter={(e) => {
                if (!isActive) e.currentTarget.style.backgroundColor = 'var(--bg-surface-hover)';
              }}
              onMouseLeave={(e) => {
                if (!isActive) e.currentTarget.style.backgroundColor = 'transparent';
              }}
            >
              <Icon size={17} color={isActive ? 'var(--primary-navy)' : 'var(--text-muted)'} />
              <span style={{ flex: 1 }}>{item.label}</span>
              {item.badge !== undefined && (
                <span
                  style={{
                    backgroundColor: 'var(--sev-critical-bg)',
                    color: 'var(--sev-critical)',
                    fontSize: '11px',
                    fontWeight: 700,
                    padding: '1px 6px',
                    borderRadius: '10px',
                    border: '1px solid var(--sev-critical-border)',
                  }}
                >
                  {item.badge}
                </span>
              )}
            </button>
          );
        })}
      </nav>

      {/* Footer Info */}
      <div
        style={{
          padding: '16px',
          borderTop: '1px solid var(--border-color)',
          fontSize: '11px',
          color: 'var(--text-muted)',
          lineHeight: 1.4,
        }}
      >
        <div><strong>Status:</strong> Read-Only Sandbox</div>
        <div>Offline Deterministic Rules</div>
      </div>
    </aside>
  );
};
