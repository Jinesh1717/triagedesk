import React, { useState, useEffect } from 'react';
import { api } from '../api/client';
import { UploadCloud, Filter, Play, Search, ChevronDown, ChevronRight, PlusCircle } from 'lucide-react';

interface Props {
  onRunTriage: () => void;
  isRunning: boolean;
}

export const AlertQueuePage: React.FC<Props> = ({ onRunTriage, isRunning }) => {
  const [alerts, setAlerts] = useState<any[]>([]);
  const [loading, setLoading] = useState(false);
  const [expandedId, setExpandedId] = useState<string | null>(null);
  const [filterSource, setFilterSource] = useState('all');
  const [searchTerm, setSearchTerm] = useState('');
  const [uploadModalOpen, setUploadModalOpen] = useState(false);
  const [ingestModalOpen, setIngestModalOpen] = useState(false);
  const [customJson, setCustomJson] = useState(
    JSON.stringify(
      {
        source_type: 'auth',
        event_type: 'login_failed',
        source_ip: '198.51.100.89',
        host: 'srv-prod-auth01',
        user: 'administrator',
        message: 'Simulated failed SSH login attempt for administrator',
      },
      null,
      2
    )
  );
  const [uploadFile, setUploadFile] = useState<File | null>(null);
  const [uploading, setUploading] = useState(false);

  useEffect(() => {
    loadAlerts();
  }, [filterSource]);

  const loadAlerts = async () => {
    setLoading(true);
    try {
      const data = await api.getAlerts({
        source: filterSource,
        search: searchTerm || undefined,
        limit: 100,
      });
      setAlerts(data);
    } catch (err: any) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const handleIngestCustom = async () => {
    try {
      const parsed = JSON.parse(customJson);
      await api.ingestAlert(parsed);
      setIngestModalOpen(false);
      await loadAlerts();
    } catch (err: any) {
      alert(`Failed to ingest alert: ${err.message}`);
    }
  };

  const handleFileUpload = async () => {
    if (!uploadFile) return;
    setUploading(true);
    try {
      await api.uploadAlerts(uploadFile, true);
      setUploadModalOpen(false);
      setUploadFile(null);
      await loadAlerts();
      onRunTriage();
    } catch (err: any) {
      alert(`Upload failed: ${err.message}`);
    } finally {
      setUploading(false);
    }
  };

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
      {/* Page Header */}
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', flexWrap: 'wrap', gap: '12px' }}>
        <div>
          <h1 style={{ fontSize: '20px', fontWeight: 700, color: 'var(--primary-navy)' }}>
            Raw Alert & Event Ingestion Queue
          </h1>
          <p style={{ fontSize: '13px', color: 'var(--text-secondary)' }}>
            Inspect incoming security telemetry before multi-agent correlation and triage.
          </p>
        </div>

        <div style={{ display: 'flex', gap: '10px' }}>
          <button
            onClick={() => setIngestModalOpen(true)}
            style={{
              display: 'inline-flex',
              alignItems: 'center',
              gap: '6px',
              backgroundColor: 'var(--bg-surface)',
              border: '1px solid var(--border-strong)',
              color: 'var(--primary-navy)',
              fontSize: '12px',
              fontWeight: 600,
              padding: '6px 12px',
              borderRadius: '6px',
            }}
          >
            <PlusCircle size={15} />
            <span>Ingest Alert</span>
          </button>

          <button
            onClick={() => setUploadModalOpen(true)}
            style={{
              display: 'inline-flex',
              alignItems: 'center',
              gap: '6px',
              backgroundColor: 'var(--bg-surface)',
              border: '1px solid var(--border-strong)',
              color: 'var(--primary-navy)',
              fontSize: '12px',
              fontWeight: 600,
              padding: '6px 12px',
              borderRadius: '6px',
            }}
          >
            <UploadCloud size={15} />
            <span>Upload Log / CSV</span>
          </button>

          <button
            onClick={onRunTriage}
            disabled={isRunning}
            style={{
              display: 'inline-flex',
              alignItems: 'center',
              gap: '6px',
              backgroundColor: 'var(--primary-navy)',
              border: 'none',
              color: '#FFFFFF',
              fontSize: '12px',
              fontWeight: 600,
              padding: '6px 14px',
              borderRadius: '6px',
            }}
          >
            <Play size={13} fill="#FFFFFF" />
            <span>{isRunning ? 'Triage Running...' : 'Triage Ingested Alerts'}</span>
          </button>
        </div>
      </div>

      {/* Filters and Search */}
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
        <Filter size={16} color="var(--text-muted)" />
        <span style={{ fontSize: '13px', fontWeight: 600, color: 'var(--text-main)' }}>Source:</span>
        {['all', 'auth', 'firewall', 'endpoint', 'web_waf', 'dns'].map((src) => (
          <button
            key={src}
            onClick={() => setFilterSource(src)}
            style={{
              border: '1px solid',
              borderColor: filterSource === src ? 'var(--accent-steel)' : 'var(--border-color)',
              backgroundColor: filterSource === src ? 'var(--bg-app)' : 'transparent',
              color: filterSource === src ? 'var(--primary-navy)' : 'var(--text-secondary)',
              fontSize: '12px',
              fontWeight: filterSource === src ? 600 : 500,
              padding: '4px 10px',
              borderRadius: '6px',
              cursor: 'pointer',
              textTransform: 'capitalize',
            }}
          >
            {src}
          </button>
        ))}

        <div style={{ display: 'flex', alignItems: 'center', gap: '6px', marginLeft: 'auto', minWidth: '220px' }}>
          <Search size={14} color="var(--text-muted)" />
          <input
            type="text"
            placeholder="Search IP, host, user, message..."
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
            onKeyDown={(e) => e.key === 'Enter' && loadAlerts()}
            style={{
              border: '1px solid var(--border-color)',
              borderRadius: '6px',
              padding: '4px 8px',
              fontSize: '12px',
              width: '100%',
            }}
          />
          <button
            onClick={loadAlerts}
            style={{
              padding: '4px 10px',
              fontSize: '12px',
              borderRadius: '6px',
              border: '1px solid var(--border-color)',
              backgroundColor: 'var(--bg-app)',
            }}
          >
            Find
          </button>
        </div>
      </div>

      {/* Custom Alert Modal */}
      {ingestModalOpen && (
        <div
          style={{
            position: 'fixed',
            inset: 0,
            backgroundColor: 'rgba(0,0,0,0.4)',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            zIndex: 100,
          }}
        >
          <div
            style={{
              backgroundColor: 'var(--bg-surface)',
              borderRadius: '8px',
              width: '500px',
              padding: '24px',
              boxShadow: '0 8px 24px rgba(0,0,0,0.15)',
            }}
          >
            <h3 style={{ fontSize: '16px', fontWeight: 700, color: 'var(--primary-navy)', marginBottom: '8px' }}>
              Ingest Simulated Alert (JSON)
            </h3>
            <textarea
              value={customJson}
              onChange={(e) => setCustomJson(e.target.value)}
              rows={10}
              style={{
                width: '100%',
                fontFamily: 'var(--font-mono)',
                fontSize: '12px',
                padding: '10px',
                borderRadius: '6px',
                border: '1px solid var(--border-color)',
                marginBottom: '16px',
              }}
            />
            <div style={{ display: 'flex', justifyContent: 'flex-end', gap: '10px' }}>
              <button
                onClick={() => setIngestModalOpen(false)}
                style={{
                  border: '1px solid var(--border-color)',
                  backgroundColor: 'transparent',
                  padding: '6px 12px',
                  borderRadius: '6px',
                  fontSize: '12px',
                }}
              >
                Cancel
              </button>
              <button
                onClick={handleIngestCustom}
                style={{
                  border: 'none',
                  backgroundColor: 'var(--primary-navy)',
                  color: '#FFF',
                  padding: '6px 14px',
                  borderRadius: '6px',
                  fontSize: '12px',
                  fontWeight: 600,
                }}
              >
                Ingest Alert
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Upload Modal */}
      {uploadModalOpen && (
        <div
          style={{
            position: 'fixed',
            inset: 0,
            backgroundColor: 'rgba(0,0,0,0.4)',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            zIndex: 100,
          }}
        >
          <div
            style={{
              backgroundColor: 'var(--bg-surface)',
              borderRadius: '8px',
              width: '450px',
              padding: '24px',
              boxShadow: '0 8px 24px rgba(0,0,0,0.15)',
            }}
          >
            <h3 style={{ fontSize: '16px', fontWeight: 700, color: 'var(--primary-navy)', marginBottom: '8px' }}>
              Upload Custom Security Telemetry
            </h3>
            <p style={{ fontSize: '12px', color: 'var(--text-secondary)', marginBottom: '16px' }}>
              Select a JSON array of events, CSV rows, or plain syslog lines.
            </p>
            <input
              type="file"
              accept=".json,.csv,.log,.txt"
              onChange={(e) => setUploadFile(e.target.files ? e.target.files[0] : null)}
              style={{ fontSize: '12px', marginBottom: '16px', width: '100%' }}
            />
            <div style={{ display: 'flex', justifyContent: 'flex-end', gap: '10px' }}>
              <button
                onClick={() => setUploadModalOpen(false)}
                style={{
                  border: '1px solid var(--border-color)',
                  backgroundColor: 'transparent',
                  padding: '6px 12px',
                  borderRadius: '6px',
                  fontSize: '12px',
                }}
              >
                Cancel
              </button>
              <button
                onClick={handleFileUpload}
                disabled={!uploadFile || uploading}
                style={{
                  border: 'none',
                  backgroundColor: 'var(--primary-navy)',
                  color: '#FFF',
                  padding: '6px 14px',
                  borderRadius: '6px',
                  fontSize: '12px',
                  fontWeight: 600,
                }}
              >
                {uploading ? 'Processing...' : 'Upload & Triage'}
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Alerts Table */}
      <div
        style={{
          backgroundColor: 'var(--bg-surface)',
          border: '1px solid var(--border-color)',
          borderRadius: '8px',
          overflow: 'hidden',
        }}
      >
        {loading ? (
          <div style={{ padding: '40px', textAlign: 'center', color: 'var(--text-muted)', fontSize: '13px' }}>
            Loading ingested alerts...
          </div>
        ) : alerts.length === 0 ? (
          <div style={{ padding: '40px', textAlign: 'center', color: 'var(--text-muted)', fontSize: '13px' }}>
            No ingested alerts match your filter. Use <strong>Load Scenario</strong> or <strong>Ingest Alert</strong> to add telemetry.
          </div>
        ) : (
          <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '12px' }}>
            <thead>
              <tr style={{ backgroundColor: 'var(--bg-app)', borderBottom: '1px solid var(--border-color)', color: 'var(--text-secondary)', textAlign: 'left' }}>
                <th style={{ padding: '8px 12px', width: '32px' }}></th>
                <th style={{ padding: '8px 12px' }}>Timestamp</th>
                <th style={{ padding: '8px 12px' }}>Source</th>
                <th style={{ padding: '8px 12px' }}>Event Type</th>
                <th style={{ padding: '8px 12px' }}>Host</th>
                <th style={{ padding: '8px 12px' }}>Source IP</th>
                <th style={{ padding: '8px 12px' }}>Summary</th>
              </tr>
            </thead>
            <tbody>
              {alerts.map((al) => {
                const isExpanded = expandedId === al.id;
                return (
                  <React.Fragment key={al.id}>
                    <tr
                      onClick={() => setExpandedId(isExpanded ? null : al.id)}
                      style={{
                        borderBottom: '1px solid var(--border-color)',
                        cursor: 'pointer',
                        backgroundColor: isExpanded ? 'var(--bg-app)' : 'transparent',
                      }}
                    >
                      <td style={{ padding: '8px 12px' }}>
                        {isExpanded ? <ChevronDown size={14} /> : <ChevronRight size={14} />}
                      </td>
                      <td style={{ padding: '8px 12px', fontFamily: 'var(--font-mono)', whiteSpace: 'nowrap' }}>
                        {al.timestamp}
                      </td>
                      <td style={{ padding: '8px 12px' }}>
                        <span style={{ padding: '2px 6px', backgroundColor: 'var(--bg-app)', borderRadius: '4px', fontWeight: 600 }}>
                          {al.source}
                        </span>
                      </td>
                      <td style={{ padding: '8px 12px', fontFamily: 'var(--font-mono)' }}>{al.event_type}</td>
                      <td style={{ padding: '8px 12px', fontFamily: 'var(--font-mono)' }}>{al.host}</td>
                      <td style={{ padding: '8px 12px', fontFamily: 'var(--font-mono)' }}>{al.source_ip}</td>
                      <td style={{ padding: '8px 12px', color: 'var(--text-secondary)', maxWidth: '340px', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
                        {al.message}
                      </td>
                    </tr>
                    {isExpanded && (
                      <tr style={{ backgroundColor: '#F8FAFC', borderBottom: '1px solid var(--border-color)' }}>
                        <td colSpan={7} style={{ padding: '12px 20px' }}>
                          <div style={{ fontSize: '11px', fontWeight: 700, color: 'var(--text-secondary)', marginBottom: '4px' }}>
                            RAW ALERT PAYLOAD ({al.id})
                          </div>
                          <pre
                            style={{
                              backgroundColor: 'var(--bg-surface)',
                              border: '1px solid var(--border-color)',
                              padding: '10px',
                              borderRadius: '6px',
                              fontSize: '11px',
                              overflowX: 'auto',
                            }}
                          >
                            {JSON.stringify(al.raw_payload, null, 2)}
                          </pre>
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
