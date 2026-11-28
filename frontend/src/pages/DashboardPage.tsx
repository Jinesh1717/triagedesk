import React from 'react';
import { DashboardStats, Incident } from '../types';
import { SeverityBadge } from '../components/SeverityBadge';
import { RiskScoreGauge } from '../components/RiskScoreGauge';
import {
  PieChart,
  Pie,
  Cell,
  ResponsiveContainer,
  BarChart,
  Bar,
  LineChart,
  Line,
  CartesianGrid,
  XAxis,
  YAxis,
  Tooltip,
} from 'recharts';
import { ShieldAlert, AlertTriangle, Clock, Layers, ArrowRight, Server } from 'lucide-react';

interface Props {
  stats: DashboardStats | null;
  incidents: Incident[];
  onSelectIncident: (id: string) => void;
  onNavigateToIncidents: () => void;
}

const SEVERITY_COLORS: Record<string, string> = {
  Critical: '#B4443A',
  High: '#C77B30',
  Medium: '#B59A2E',
  Low: '#4F8A6B',
  Info: '#6B7C93',
};

export const DashboardPage: React.FC<Props> = ({
  stats,
  incidents,
  onSelectIncident,
  onNavigateToIncidents,
}) => {
  const pieData = Object.entries(stats?.severity_distribution || {}).map(([name, value]) => ({
    name,
    value,
    color: SEVERITY_COLORS[name] || '#6B7C93',
  }));

  const barData = Object.entries(stats?.category_distribution || {}).map(([name, count]) => ({
    category: name.length > 15 ? name.substring(0, 14) + '…' : name,
    fullName: name,
    count,
  }));

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
      {/* Page Header */}
      <div>
        <h1 style={{ fontSize: '20px', fontWeight: 700, color: 'var(--primary-navy)' }}>
          Security Operations Triage Console
        </h1>
        <p style={{ fontSize: '13px', color: 'var(--text-secondary)' }}>
          Simulated SOC alert ingestion, pattern correlation, autonomous threat classification, and analyst reports.
        </p>
      </div>

      {/* KPI Cards */}
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: '16px' }}>
        <div
          style={{
            backgroundColor: 'var(--bg-surface)',
            border: '1px solid var(--border-color)',
            borderRadius: '8px',
            padding: '16px',
            display: 'flex',
            alignItems: 'center',
            gap: '14px',
          }}
        >
          <div
            style={{
              width: '42px',
              height: '42px',
              borderRadius: '8px',
              backgroundColor: 'var(--bg-app)',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
            }}
          >
            <Layers size={22} color="var(--primary-navy)" />
          </div>
          <div>
            <div style={{ fontSize: '12px', color: 'var(--text-secondary)', fontWeight: 500 }}>
              Alerts Ingested
            </div>
            <div className="tabular-nums" style={{ fontSize: '22px', fontWeight: 700, color: 'var(--text-main)' }}>
              {stats?.alerts_ingested || 0}
            </div>
          </div>
        </div>

        <div
          style={{
            backgroundColor: 'var(--bg-surface)',
            border: '1px solid var(--border-color)',
            borderRadius: '8px',
            padding: '16px',
            display: 'flex',
            alignItems: 'center',
            gap: '14px',
          }}
        >
          <div
            style={{
              width: '42px',
              height: '42px',
              borderRadius: '8px',
              backgroundColor: 'var(--bg-app)',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
            }}
          >
            <ShieldAlert size={22} color="var(--accent-steel)" />
          </div>
          <div>
            <div style={{ fontSize: '12px', color: 'var(--text-secondary)', fontWeight: 500 }}>
              Triaged Incidents
            </div>
            <div className="tabular-nums" style={{ fontSize: '22px', fontWeight: 700, color: 'var(--text-main)' }}>
              {stats?.incidents_total || 0}
            </div>
          </div>
        </div>

        <div
          style={{
            backgroundColor: 'var(--bg-surface)',
            border: '1px solid var(--border-color)',
            borderRadius: '8px',
            padding: '16px',
            display: 'flex',
            alignItems: 'center',
            gap: '14px',
          }}
        >
          <div
            style={{
              width: '42px',
              height: '42px',
              borderRadius: '8px',
              backgroundColor: 'var(--sev-critical-bg)',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
            }}
          >
            <AlertTriangle size={22} color="var(--sev-critical)" />
          </div>
          <div>
            <div style={{ fontSize: '12px', color: 'var(--text-secondary)', fontWeight: 500 }}>
              Critical Open
            </div>
            <div className="tabular-nums" style={{ fontSize: '22px', fontWeight: 700, color: 'var(--sev-critical)' }}>
              {stats?.critical_open || 0}
            </div>
          </div>
        </div>

        <div
          style={{
            backgroundColor: 'var(--bg-surface)',
            border: '1px solid var(--border-color)',
            borderRadius: '8px',
            padding: '16px',
            display: 'flex',
            alignItems: 'center',
            gap: '14px',
          }}
        >
          <div
            style={{
              width: '42px',
              height: '42px',
              borderRadius: '8px',
              backgroundColor: 'var(--bg-app)',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
            }}
          >
            <Clock size={22} color="var(--text-secondary)" />
          </div>
          <div>
            <div style={{ fontSize: '12px', color: 'var(--text-secondary)', fontWeight: 500 }}>
              Avg Tool Latency
            </div>
            <div className="tabular-nums" style={{ fontSize: '22px', fontWeight: 700, color: 'var(--text-main)' }}>
              {stats?.avg_tool_duration_ms || 0} ms
            </div>
          </div>
        </div>
      </div>

      {/* Visual Charts Grid */}
      <div style={{ display: 'grid', gridTemplateColumns: '1fr 2fr', gap: '16px' }}>
        {/* Severity Donut */}
        <div
          style={{
            backgroundColor: 'var(--bg-surface)',
            border: '1px solid var(--border-color)',
            borderRadius: '8px',
            padding: '18px',
          }}
        >
          <h2 style={{ fontSize: '14px', fontWeight: 600, color: 'var(--primary-navy)', marginBottom: '12px' }}>
            Severity Distribution
          </h2>
          {pieData.length === 0 ? (
            <div style={{ padding: '40px 0', textAlign: 'center', color: 'var(--text-muted)', fontSize: '13px' }}>
              No incidents recorded yet. Load a scenario to begin.
            </div>
          ) : (
            <div style={{ height: '200px' }}>
              <ResponsiveContainer width="100%" height="100%">
                <PieChart>
                  <Pie
                    data={pieData}
                    cx="50%"
                    cy="50%"
                    innerRadius={50}
                    outerRadius={80}
                    paddingAngle={3}
                    dataKey="value"
                  >
                    {pieData.map((entry, index) => (
                      <Cell key={`cell-${index}`} fill={entry.color} />
                    ))}
                  </Pie>
                  <Tooltip
                    contentStyle={{
                      backgroundColor: 'var(--bg-surface)',
                      border: '1px solid var(--border-color)',
                      borderRadius: '6px',
                      fontSize: '12px',
                    }}
                  />
                </PieChart>
              </ResponsiveContainer>
              <div style={{ display: 'flex', justifyContent: 'center', gap: '12px', flexWrap: 'wrap', marginTop: '8px' }}>
                {pieData.map((d) => (
                  <div key={d.name} style={{ display: 'flex', alignItems: 'center', gap: '4px', fontSize: '11px' }}>
                    <span style={{ width: '8px', height: '8px', borderRadius: '50%', backgroundColor: d.color }} />
                    <span style={{ color: 'var(--text-secondary)' }}>{d.name}:</span>
                    <strong className="tabular-nums">{d.value}</strong>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>

        {/* Category Breakdown Bar Chart */}
        <div
          style={{
            backgroundColor: 'var(--bg-surface)',
            border: '1px solid var(--border-color)',
            borderRadius: '8px',
            padding: '18px',
          }}
        >
          <h2 style={{ fontSize: '14px', fontWeight: 600, color: 'var(--primary-navy)', marginBottom: '12px' }}>
            Threat Categories Assessed
          </h2>
          {barData.length === 0 ? (
            <div style={{ padding: '40px 0', textAlign: 'center', color: 'var(--text-muted)', fontSize: '13px' }}>
              No category data yet. Run triage on alerts to classify.
            </div>
          ) : (
            <div style={{ height: '220px' }}>
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={barData} margin={{ top: 10, right: 10, left: -20, bottom: 20 }}>
                  <XAxis dataKey="category" tick={{ fontSize: 11, fill: '#64748B' }} angle={-15} textAnchor="end" />
                  <YAxis allowDecimals={false} tick={{ fontSize: 11, fill: '#64748B' }} />
                  <Tooltip
                    formatter={(val: any, name: any, item: any) => [val, item.payload.fullName]}
                    contentStyle={{
                      backgroundColor: 'var(--bg-surface)',
                      border: '1px solid var(--border-color)',
                      borderRadius: '6px',
                      fontSize: '12px',
                    }}
                  />
                  <Bar dataKey="count" fill="var(--accent-steel)" radius={[4, 4, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          )}
        </div>
      </div>

      {/* Second Visual Row: Alerts Over Time + Top Affected Assets */}
      <div style={{ display: 'grid', gridTemplateColumns: '2fr 1fr', gap: '16px' }}>
        <div
          style={{
            backgroundColor: 'var(--bg-surface)',
            border: '1px solid var(--border-color)',
            borderRadius: '8px',
            padding: '18px',
          }}
        >
          <h2 style={{ fontSize: '14px', fontWeight: 600, color: 'var(--primary-navy)', marginBottom: '12px' }}>
            Alerts Ingested Over Time (UTC)
          </h2>
          {(stats?.alerts_over_time || []).length === 0 ? (
            <div style={{ padding: '40px 0', textAlign: 'center', color: 'var(--text-muted)', fontSize: '13px' }}>
              No alert time-series data yet.
            </div>
          ) : (
            <div style={{ height: '190px' }}>
              <ResponsiveContainer width="100%" height="100%">
                <LineChart data={stats?.alerts_over_time || []} margin={{ top: 10, right: 16, left: -20, bottom: 5 }}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" />
                  <XAxis dataKey="time" tick={{ fontSize: 11, fill: '#64748B' }} />
                  <YAxis allowDecimals={false} tick={{ fontSize: 11, fill: '#64748B' }} />
                  <Tooltip
                    contentStyle={{
                      backgroundColor: 'var(--bg-surface)',
                      border: '1px solid var(--border-color)',
                      borderRadius: '6px',
                      fontSize: '12px',
                    }}
                  />
                  <Line type="monotone" dataKey="alerts" stroke="#1F3A5F" strokeWidth={2} dot={{ r: 3, fill: '#3B6EA5' }} />
                </LineChart>
              </ResponsiveContainer>
            </div>
          )}
        </div>

        <div
          style={{
            backgroundColor: 'var(--bg-surface)',
            border: '1px solid var(--border-color)',
            borderRadius: '8px',
            padding: '18px',
          }}
        >
          <div style={{ display: 'flex', alignItems: 'center', gap: '6px', marginBottom: '12px' }}>
            <Server size={15} color="var(--primary-navy)" />
            <h2 style={{ fontSize: '14px', fontWeight: 600, color: 'var(--primary-navy)' }}>
              Top Affected Assets
            </h2>
          </div>
          {(stats?.top_affected_assets || []).length === 0 ? (
            <div style={{ padding: '40px 0', textAlign: 'center', color: 'var(--text-muted)', fontSize: '13px' }}>
              No affected assets recorded yet.
            </div>
          ) : (
            <div style={{ display: 'flex', flexDirection: 'column', gap: '10px' }}>
              {(stats?.top_affected_assets || []).map((item) => (
                <div
                  key={item.asset}
                  style={{
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'space-between',
                    padding: '8px 10px',
                    backgroundColor: 'var(--bg-app)',
                    borderRadius: '6px',
                    fontSize: '12px',
                  }}
                >
                  <span style={{ fontFamily: 'var(--font-mono)', fontWeight: 600, color: 'var(--text-main)' }}>
                    {item.asset}
                  </span>
                  <span
                    className="tabular-nums"
                    style={{
                      fontWeight: 700,
                      color: 'var(--primary-navy)',
                      backgroundColor: 'var(--bg-surface)',
                      padding: '2px 8px',
                      borderRadius: '4px',
                      border: '1px solid var(--border-color)',
                    }}
                  >
                    {item.incidents} {item.incidents === 1 ? 'incident' : 'incidents'}
                  </span>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>

      {/* Recent Incidents Queue */}
      <div
        style={{
          backgroundColor: 'var(--bg-surface)',
          border: '1px solid var(--border-color)',
          borderRadius: '8px',
          padding: '18px',
        }}
      >
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '12px' }}>
          <h2 style={{ fontSize: '14px', fontWeight: 600, color: 'var(--primary-navy)' }}>
            Active Incident Triage Queue
          </h2>
          <button
            onClick={onNavigateToIncidents}
            style={{
              background: 'none',
              border: 'none',
              color: 'var(--accent-steel)',
              fontSize: '12px',
              fontWeight: 600,
              display: 'flex',
              alignItems: 'center',
              gap: '4px',
            }}
          >
            View all ({incidents.length}) <ArrowRight size={14} />
          </button>
        </div>

        {incidents.length === 0 ? (
          <div style={{ padding: '30px', textAlign: 'center', color: 'var(--text-muted)', fontSize: '13px' }}>
            No incidents present. Click <strong>Load Scenario</strong> above to run an automated simulation!
          </div>
        ) : (
          <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '13px' }}>
            <thead>
              <tr style={{ borderBottom: '1px solid var(--border-color)', color: 'var(--text-secondary)', textAlign: 'left' }}>
                <th style={{ padding: '8px 10px', fontWeight: 600 }}>Incident ID</th>
                <th style={{ padding: '8px 10px', fontWeight: 600 }}>Title</th>
                <th style={{ padding: '8px 10px', fontWeight: 600 }}>Category</th>
                <th style={{ padding: '8px 10px', fontWeight: 600 }}>Severity</th>
                <th style={{ padding: '8px 10px', fontWeight: 600 }}>Risk Score</th>
                <th style={{ padding: '8px 10px', fontWeight: 600 }}>Status</th>
                <th style={{ padding: '8px 10px', fontWeight: 600 }}>Action</th>
              </tr>
            </thead>
            <tbody>
              {incidents.slice(0, 5).map((inc) => (
                <tr
                  key={inc.id}
                  style={{ borderBottom: '1px solid var(--border-color)', cursor: 'pointer' }}
                  onClick={() => onSelectIncident(inc.id)}
                  onMouseEnter={(e) => (e.currentTarget.style.backgroundColor = 'var(--bg-app)')}
                  onMouseLeave={(e) => (e.currentTarget.style.backgroundColor = 'transparent')}
                >
                  <td style={{ padding: '10px', fontFamily: 'var(--font-mono)', fontSize: '12px', color: 'var(--primary-navy)' }}>
                    {inc.id}
                  </td>
                  <td style={{ padding: '10px', fontWeight: 500, color: 'var(--text-main)' }}>
                    {inc.title}
                  </td>
                  <td style={{ padding: '10px', color: 'var(--text-secondary)' }}>
                    {inc.threat_category || 'Assessing'}
                  </td>
                  <td style={{ padding: '10px' }}>
                    <SeverityBadge severity={inc.severity || 'Info'} size="sm" />
                  </td>
                  <td style={{ padding: '10px' }}>
                    <RiskScoreGauge score={inc.risk_score} />
                  </td>
                  <td style={{ padding: '10px' }}>
                    <span
                      style={{
                        fontSize: '11px',
                        fontWeight: 600,
                        padding: '2px 8px',
                        borderRadius: '4px',
                        backgroundColor: inc.status === 'APPROVED' ? 'var(--sev-low-bg)' : inc.status === 'REJECTED' ? 'var(--sev-critical-bg)' : 'var(--bg-app)',
                        color: inc.status === 'APPROVED' ? 'var(--sev-low)' : inc.status === 'REJECTED' ? 'var(--sev-critical)' : 'var(--text-secondary)',
                      }}
                    >
                      {inc.status}
                    </span>
                  </td>
                  <td style={{ padding: '10px' }}>
                    <span style={{ color: 'var(--accent-steel)', fontWeight: 600, fontSize: '12px' }}>
                      Review →
                    </span>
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
