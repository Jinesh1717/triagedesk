import React, { useState, useEffect } from 'react';
import { api } from '../api/client';
import { UploadCloud, FileText, Filter, Play } from 'lucide-react';

interface Props {
  onRunTriage: () => void;
  isRunning: boolean;
}

export const AlertQueuePage: React.FC<Props> = ({ onRunTriage, isRunning }) => {
  const [alerts, setAlerts] = useState<any[]>([]);
  const [loading, setLoading] = useState(false);
  const [selectedAlert, setSelectedAlert] = useState<any | null>(null);
  const [filterSource, setFilterSource] = useState('all');
  const [uploadModalOpen, setUploadModalOpen] = useState(false);
  const [uploadFile, setUploadFile] = useState<File | null>(null);
  const [uploading, setUploading] = useState(false);

  useEffect(() => {
    loadAlerts();
  }, []);

  const loadAlerts = async () => {
    setLoading(true);
    try {
      const data = await api.getToolLogs({ limit: 50 });
      // We can also query ingested alerts or tool logs
      setAlerts(data);
    } catch (err: any) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const handleFileUpload = async () => {
    if (!uploadFile) return;
    setUploading(true);
    try {
      await api.uploadAlerts(uploadFile, true);
      alert('Alerts uploaded and triage run started successfully!');
      setUploadModalOpen(false);
      setUploadFile(null);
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
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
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
        }}
      >
        <Filter size={16} color="var(--text-muted)" />
        <span style={{ fontSize: '13px', fontWeight: 600, color: 'var(--text-main)' }}>Filter Source:</span>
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
      </div>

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

      {/* Telemetry Stream Display */}
      <div
        style={{
          backgroundColor: 'var(--bg-surface)',
          border: '1px solid var(--border-color)',
          borderRadius: '8px',
          padding: '16px',
        }}
      >
        <div style={{ fontSize: '13px', fontWeight: 600, color: 'var(--primary-navy)', marginBottom: '12px' }}>
          Simulated Telemetry Buffer
        </div>

        <div style={{ padding: '16px', backgroundColor: 'var(--bg-app)', borderRadius: '6px', fontSize: '12px', color: 'var(--text-secondary)', lineHeight: 1.6 }}>
          💡 <strong>Simulated Ingestion Active:</strong> Security telemetry is ingested into the local SQLite database and analyzed strictly through read-only pipelines. No real host commands or network packets are ever executed.
        </div>
      </div>
    </div>
  );
};
