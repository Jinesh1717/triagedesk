import React, { useState, useEffect } from 'react';
import { api } from '../api/client';
import { ToolLog } from '../types';
import { Activity, ChevronDown, ChevronRight, CheckCircle2, AlertCircle, RefreshCw } from 'lucide-react';

export const ToolLogsPage: React.FC = () => {
  const [logs, setLogs] = useState<ToolLog[]>([]);
  const [loading, setLoading] = useState(false);
  const [toolFilter, setToolFilter] = useState('all');
  const [statusFilter, setStatusFilter] = useState('all');
  const [expandedId, setExpandedId] = useState<number | null>(null);

  useEffect(() => {
    fetchLogs();
  }, [toolFilter, statusFilter]);

  const fetchLogs = async () => {
    setLoading(true);
    try {
      const data = await api.getToolLogs({
        tool: toolFilter === 'all' ? undefined : toolFilter,
        status: statusFilter === 'all' ? undefined : statusFilter,
        limit: 100,
      });
      setLogs(data);
    } catch (err: any) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const toggleRow = (id: number) => {
    setExpandedId(expandedId === id ? null : id);
  };

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
      {/* Header */}
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <div>
          <h1 style={{ fontSize: '20px', fontWeight: 700, color: 'var(--primary-navy)' }}>
            Structured Tool Invocation Logs
          </h1>
          <p style={{ fontSize: '13px', color: 'var(--text-secondary)' }}>
            Every tool invoked through ToolRegistry is audited, timestamped, and stored with execution telemetry.
          </p>
        </div>

        <button
          onClick={fetchLogs}
          style={{
            display: 'inline-flex',
            alignItems: 'center',
            gap: '6px',
            fontSize: '12px',
            fontWeight: 600,
            padding: '6px 12px',
            borderRadius: '6px',
            border: '1px solid var(--border-color)',
            backgroundColor: 'var(--bg-surface)',
          }}
        >
          <RefreshCw size={14} /> Refresh Logs
        </button>
      </div>

      {/* Filter Bar */}
      <div
        style={{
          display: 'flex',
          gap: '12px',
          alignItems: 'center',
          backgroundColor: 'var(--bg-surface)',
          padding: '12px 16px',
          border: '1px solid var(--border-color)',
          borderRadius: '8px',
        }}
      >
        <span style={{ fontSize: '12px', fontWeight: 600, color: 'var(--text-secondary)' }}>Filter Tool:</span>
        <select
          value={toolFilter}
          onChange={(e) => setToolFilter(e.target.value)}
          style={{ fontSize: '12px', padding: '4px 8px', borderRadius: '6px', border: '1px solid var(--border-color)' }}
        >
          <option value="all">All Tools</option>
          <option value="parse_log">parse_log</option>
          <option value="extract_iocs">extract_iocs</option>
          <option value="threat_intel_lookup">threat_intel_lookup</option>
          <option value="mitre_map">mitre_map</option>
          <option value="score_risk">score_risk</option>
          <option value="generate_report">generate_report</option>
        </select>

        <span style={{ fontSize: '12px', fontWeight: 600, color: 'var(--text-secondary)', marginLeft: '12px' }}>
          Status:
        </span>
        <select
          value={statusFilter}
          onChange={(e) => setStatusFilter(e.target.value)}
          style={{ fontSize: '12px', padding: '4px 8px', borderRadius: '6px', border: '1px solid var(--border-color)' }}
        >
          <option value="all">All Statuses</option>
          <option value="success">Success</option>
          <option value="retry">Retry</option>
          <option value="error">Error</option>
        </select>
      </div>

      {/* Logs Table */}
      <div
        style={{
          backgroundColor: 'var(--bg-surface)',
          border: '1px solid var(--border-color)',
          borderRadius: '8px',
          overflow: 'hidden',
        }}
      >
        {logs.length === 0 ? (
          <div style={{ padding: '40px', textAlign: 'center', color: 'var(--text-muted)', fontSize: '13px' }}>
            No tool invocation logs matched filter.
          </div>
        ) : (
          <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '12px' }}>
            <thead>
              <tr style={{ backgroundColor: 'var(--bg-app)', borderBottom: '1px solid var(--border-color)', color: 'var(--text-secondary)', textAlign: 'left' }}>
                <th style={{ padding: '8px 12px', width: '32px' }}></th>
                <th style={{ padding: '8px 12px' }}>Timestamp</th>
                <th style={{ padding: '8px 12px' }}>Agent</th>
                <th style={{ padding: '8px 12px' }}>Tool</th>
                <th style={{ padding: '8px 12px' }}>Run ID</th>
                <th style={{ padding: '8px 12px' }}>Duration</th>
                <th style={{ padding: '8px 12px' }}>Status</th>
              </tr>
            </thead>
            <tbody>
              {logs.map((log) => {
                const isExpanded = expandedId === log.id;
                return (
                  <React.Fragment key={log.id}>
                    <tr
                      onClick={() => toggleRow(log.id)}
                      style={{
                        borderBottom: '1px solid var(--border-color)',
                        cursor: 'pointer',
                        backgroundColor: isExpanded ? 'var(--bg-app)' : 'transparent',
                      }}
                    >
                      <td style={{ padding: '8px 12px' }}>
                        {isExpanded ? <ChevronDown size={14} /> : <ChevronRight size={14} />}
                      </td>
                      <td style={{ padding: '8px 12px', fontFamily: 'var(--font-mono)' }}>
                        {new Date(log.timestamp).toLocaleTimeString()}
                      </td>
                      <td style={{ padding: '8px 12px', fontWeight: 600, color: 'var(--primary-navy)' }}>
                        {log.agent}
                      </td>
                      <td style={{ padding: '8px 12px', fontFamily: 'var(--font-mono)', fontWeight: 600 }}>
                        {log.tool}
                      </td>
                      <td style={{ padding: '8px 12px', fontFamily: 'var(--font-mono)', color: 'var(--text-muted)' }}>
                        {log.run_id}
                      </td>
                      <td style={{ padding: '8px 12px' }} className="tabular-nums">
                        {log.duration_ms} ms
                      </td>
                      <td style={{ padding: '8px 12px' }}>
                        <span
                          style={{
                            display: 'inline-flex',
                            alignItems: 'center',
                            gap: '4px',
                            padding: '2px 6px',
                            borderRadius: '4px',
                            fontWeight: 600,
                            fontSize: '11px',
                            backgroundColor:
                              log.status === 'success'
                                ? 'var(--sev-low-bg)'
                                : log.status === 'retry'
                                ? 'var(--sev-high-bg)'
                                : 'var(--sev-critical-bg)',
                            color:
                              log.status === 'success'
                                ? 'var(--sev-low)'
                                : log.status === 'retry'
                                ? 'var(--sev-high)'
                                : 'var(--sev-critical)',
                          }}
                        >
                          {log.status === 'success' ? (
                            <CheckCircle2 size={12} />
                          ) : (
                            <AlertCircle size={12} />
                          )}
                          {log.status.toUpperCase()}
                        </span>
                      </td>
                    </tr>
                    {isExpanded && (
                      <tr style={{ backgroundColor: '#F8FAFC', borderBottom: '1px solid var(--border-color)' }}>
                        <td colSpan={7} style={{ padding: '14px 20px' }}>
                          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '16px' }}>
                            <div>
                              <div style={{ fontSize: '11px', fontWeight: 700, color: 'var(--text-secondary)', marginBottom: '4px' }}>
                                REDACTED / VALIDATED INPUT PAYLOAD
                              </div>
                              <pre
                                style={{
                                  backgroundColor: 'var(--bg-surface)',
                                  border: '1px solid var(--border-color)',
                                  padding: '10px',
                                  borderRadius: '6px',
                                  fontSize: '11px',
                                  maxHeight: '140px',
                                  overflowY: 'auto',
                                }}
                              >
                                {JSON.stringify(log.input_payload, null, 2)}
                              </pre>
                            </div>

                            <div>
                              <div style={{ fontSize: '11px', fontWeight: 700, color: 'var(--text-secondary)', marginBottom: '4px' }}>
                                STRUCTURED OUTPUT SUMMARY
                              </div>
                              <pre
                                style={{
                                  backgroundColor: 'var(--bg-surface)',
                                  border: '1px solid var(--border-color)',
                                  padding: '10px',
                                  borderRadius: '6px',
                                  fontSize: '11px',
                                  maxHeight: '140px',
                                  overflowY: 'auto',
                                }}
                              >
                                {JSON.stringify(log.output_summary, null, 2)}
                              </pre>
                            </div>
                          </div>

                          {log.error_message && (
                            <div style={{ marginTop: '10px', color: 'var(--sev-critical)', fontSize: '11px' }}>
                              <strong>Error details:</strong> {log.error_message}
                            </div>
                          )}
                        </td>
                      </tr>
                    )}
                  </React.Fragment>
                );
              })}
            </tbody>
          </table>
        )}
      </div>
    </div>
  );
};
