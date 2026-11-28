import React, { useState } from 'react';
import { Incident } from '../types';
import { SeverityBadge } from '../components/SeverityBadge';
import { RiskScoreGauge } from '../components/RiskScoreGauge';
import { Search, Filter, ShieldAlert } from 'lucide-react';

interface Props {
  incidents: Incident[];
  onSelectIncident: (id: string) => void;
}

export const IncidentsPage: React.FC<Props> = ({ incidents, onSelectIncident }) => {
  const [searchTerm, setSearchTerm] = useState('');
  const [severityFilter, setSeverityFilter] = useState('all');
  const [statusFilter, setStatusFilter] = useState('all');

  const filtered = incidents.filter((inc) => {
    const matchSearch =
      inc.id.toLowerCase().includes(searchTerm.toLowerCase()) ||
      inc.title.toLowerCase().includes(searchTerm.toLowerCase()) ||
      (inc.threat_category || '').toLowerCase().includes(searchTerm.toLowerCase());

    const matchSev = severityFilter === 'all' || (inc.severity || '').toLowerCase() === severityFilter.toLowerCase();
    const matchStatus = statusFilter === 'all' || inc.status.toLowerCase() === statusFilter.toLowerCase();

    return matchSearch && matchSev && matchStatus;
  });

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
      {/* Header */}
      <div>
        <h1 style={{ fontSize: '20px', fontWeight: 700, color: 'var(--primary-navy)' }}>
          Correlated Security Incidents
        </h1>
        <p style={{ fontSize: '13px', color: 'var(--text-secondary)' }}>
          Review prioritized security incidents, inspect mathematical scoring, and approve analyst triage reports.
        </p>
      </div>

      {/* Filter and Search Bar */}
      <div
        style={{
          display: 'flex',
          gap: '12px',
          alignItems: 'center',
          backgroundColor: 'var(--bg-surface)',
          padding: '12px 16px',
          border: '1px solid var(--border-color)',
          borderRadius: '8px',
          flexWrap: 'wrap',
        }}
      >
        <div style={{ display: 'flex', alignItems: 'center', gap: '8px', flex: 1, minWidth: '240px' }}>
          <Search size={16} color="var(--text-muted)" />
          <input
            type="text"
            placeholder="Search incident ID, title, or category..."
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
            style={{
              width: '100%',
              border: 'none',
              outline: 'none',
              fontSize: '13px',
              backgroundColor: 'transparent',
              color: 'var(--text-main)',
            }}
          />
        </div>

        <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
          <span style={{ fontSize: '12px', color: 'var(--text-secondary)', fontWeight: 500 }}>Severity:</span>
          <select
            value={severityFilter}
            onChange={(e) => setSeverityFilter(e.target.value)}
            style={{
              fontSize: '12px',
              padding: '4px 8px',
              borderRadius: '6px',
              border: '1px solid var(--border-color)',
              outline: 'none',
            }}
          >
            <option value="all">All Severities</option>
            <option value="critical">Critical</option>
            <option value="high">High</option>
            <option value="medium">Medium</option>
            <option value="low">Low</option>
            <option value="info">Info</option>
          </select>
        </div>

        <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
          <span style={{ fontSize: '12px', color: 'var(--text-secondary)', fontWeight: 500 }}>Status:</span>
          <select
            value={statusFilter}
            onChange={(e) => setStatusFilter(e.target.value)}
            style={{
              fontSize: '12px',
              padding: '4px 8px',
              borderRadius: '6px',
              border: '1px solid var(--border-color)',
              outline: 'none',
            }}
          >
            <option value="all">All Statuses</option>
            <option value="awaiting_analyst_review">Awaiting Review</option>
            <option value="approved">Approved</option>
            <option value="rejected">Rejected</option>
          </select>
        </div>
      </div>

      {/* Incidents Table */}
      <div
        style={{
          backgroundColor: 'var(--bg-surface)',
          border: '1px solid var(--border-color)',
          borderRadius: '8px',
          overflow: 'hidden',
        }}
      >
        {filtered.length === 0 ? (
          <div style={{ padding: '48px', textAlign: 'center', color: 'var(--text-muted)' }}>
            <ShieldAlert size={36} color="var(--border-strong)" style={{ margin: '0 auto 12px auto' }} />
            <div style={{ fontSize: '14px', fontWeight: 600, color: 'var(--text-secondary)' }}>
              No incidents found
            </div>
            <div style={{ fontSize: '12px' }}>
              Load a demonstration scenario from the top bar to inspect triage runs.
            </div>
          </div>
        ) : (
          <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '13px' }}>
            <thead>
              <tr style={{ borderBottom: '1px solid var(--border-color)', backgroundColor: 'var(--bg-app)', color: 'var(--text-secondary)', textAlign: 'left' }}>
                <th style={{ padding: '10px 14px', fontWeight: 600 }}>Incident ID</th>
                <th style={{ padding: '10px 14px', fontWeight: 600 }}>Title</th>
                <th style={{ padding: '10px 14px', fontWeight: 600 }}>Category</th>
                <th style={{ padding: '10px 14px', fontWeight: 600 }}>Severity</th>
                <th style={{ padding: '10px 14px', fontWeight: 600 }}>Risk Score</th>
                <th style={{ padding: '10px 14px', fontWeight: 600 }}>Status</th>
                <th style={{ padding: '10px 14px', fontWeight: 600 }}>Created</th>
                <th style={{ padding: '10px 14px', fontWeight: 600 }}>Action</th>
              </tr>
            </thead>
            <tbody>
              {filtered.map((inc) => (
                <tr
                  key={inc.id}
                  style={{ borderBottom: '1px solid var(--border-color)', cursor: 'pointer' }}
                  onClick={() => onSelectIncident(inc.id)}
                  onMouseEnter={(e) => (e.currentTarget.style.backgroundColor = 'var(--bg-app)')}
                  onMouseLeave={(e) => (e.currentTarget.style.backgroundColor = 'transparent')}
                >
                  <td style={{ padding: '12px 14px', fontFamily: 'var(--font-mono)', fontSize: '12px', fontWeight: 600, color: 'var(--primary-navy)' }}>
                    {inc.id}
                  </td>
                  <td style={{ padding: '12px 14px', fontWeight: 500, color: 'var(--text-main)' }}>
                    {inc.title}
                  </td>
                  <td style={{ padding: '12px 14px', color: 'var(--text-secondary)' }}>
                    {inc.threat_category || 'N/A'}
                  </td>
                  <td style={{ padding: '12px 14px' }}>
                    <SeverityBadge severity={inc.severity || 'Info'} size="sm" />
                  </td>
                  <td style={{ padding: '12px 14px' }}>
                    <RiskScoreGauge score={inc.risk_score} />
                  </td>
                  <td style={{ padding: '12px 14px' }}>
                    <span
                      style={{
                        fontSize: '11px',
                        fontWeight: 600,
                        padding: '2px 8px',
                        borderRadius: '4px',
                        backgroundColor:
                          inc.status === 'APPROVED'
                            ? 'var(--sev-low-bg)'
                            : inc.status === 'REJECTED'
                            ? 'var(--sev-critical-bg)'
                            : 'var(--bg-app)',
                        color:
                          inc.status === 'APPROVED'
                            ? 'var(--sev-low)'
                            : inc.status === 'REJECTED'
                            ? 'var(--sev-critical)'
                            : 'var(--text-secondary)',
                      }}
                    >
                      {inc.status}
                    </span>
                  </td>
                  <td style={{ padding: '12px 14px', fontSize: '12px', color: 'var(--text-muted)' }}>
                    {inc.created_at ? new Date(inc.created_at).toLocaleTimeString() : 'N/A'}
                  </td>
                  <td style={{ padding: '12px 14px' }}>
                    <button
                      onClick={(e) => {
                        e.stopPropagation();
                        onSelectIncident(inc.id);
                      }}
                      style={{
                        padding: '4px 10px',
                        fontSize: '12px',
                        fontWeight: 600,
                        borderRadius: '4px',
                        border: '1px solid var(--border-strong)',
                        backgroundColor: 'var(--bg-surface)',
                        color: 'var(--primary-navy)',
                      }}
                    >
                      Open Detail
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>
    </div>
  );
};
