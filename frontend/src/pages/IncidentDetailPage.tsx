import React, { useState, useEffect } from 'react';
import { api } from '../api/client';
import { Incident, TriageReport } from '../types';
import { SeverityBadge } from '../components/SeverityBadge';
import { RiskScoreGauge } from '../components/RiskScoreGauge';
import { WorkflowStepper } from '../components/WorkflowStepper';
import {
  ArrowLeft,
  CheckCircle,
  XCircle,
  Download,
  Printer,
  Shield,
  Layers,
  FileCheck2,
  Cpu,
  HelpCircle,
  AlertTriangle,
} from 'lucide-react';

interface Props {
  incidentId: string;
  onBack: () => void;
}

export const IncidentDetailPage: React.FC<Props> = ({ incidentId, onBack }) => {
  const [incident, setIncident] = useState<Incident | null>(null);
  const [loading, setLoading] = useState(true);
  const [activeTab, setActiveTab] = useState<'timeline' | 'evidence' | 'classification' | 'prioritisation' | 'trace' | 'report'>('timeline');
  const [reviewing, setReviewing] = useState(false);
  const [analystComment, setAnalystComment] = useState('');
  const [editableMarkdown, setEditableMarkdown] = useState('');

  useEffect(() => {
    loadIncident();
  }, [incidentId]);

  const loadIncident = async () => {
    setLoading(true);
    try {
      const data = await api.getIncidentDetail(incidentId);
      setIncident(data);
      if (data.report?.markdown_content) {
        setEditableMarkdown(data.report.markdown_content);
      }
    } catch (err: any) {
      alert(`Error loading incident: ${err.message}`);
    } finally {
      setLoading(false);
    }
  };

  const handleReview = async (status: 'approved' | 'rejected') => {
    setReviewing(true);
    try {
      await api.reviewIncident(incidentId, status, 'SOC Analyst (Jane Doe)', analystComment || `Incident triage ${status}.`);
      await loadIncident();
    } catch (err: any) {
      alert(`Review action failed: ${err.message}`);
    } finally {
      setReviewing(false);
    }
  };

  const downloadMarkdown = () => {
    const blob = new Blob([editableMarkdown], { type: 'text/markdown' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `TriageReport-${incidentId}.md`;
    a.click();
    URL.revokeObjectURL(url);
  };

  const openPrintHtml = () => {
    window.open(api.getReportUrl(incidentId, 'html'), '_blank');
  };

  if (loading || !incident) {
    return (
      <div style={{ padding: '60px', textAlign: 'center', color: 'var(--text-secondary)' }}>
        Loading incident details for {incidentId}...
      </div>
    );
  }

  const report: TriageReport | undefined = incident.report;

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
      {/* Back button */}
      <div>
        <button
          onClick={onBack}
          style={{
            display: 'inline-flex',
            alignItems: 'center',
            gap: '6px',
            background: 'none',
            border: 'none',
            color: 'var(--accent-steel)',
            fontSize: '13px',
            fontWeight: 600,
          }}
        >
          <ArrowLeft size={16} /> Back to Incidents Queue
        </button>
      </div>

      {/* Incident Header Card */}
      <div
        style={{
          backgroundColor: 'var(--bg-surface)',
          border: '1px solid var(--border-color)',
          borderRadius: '8px',
          padding: '20px',
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'flex-start',
        }}
      >
        <div>
          <div style={{ display: 'flex', alignItems: 'center', gap: '10px', marginBottom: '8px' }}>
            <span style={{ fontFamily: 'var(--font-mono)', fontSize: '13px', fontWeight: 700, color: 'var(--primary-navy)' }}>
              {incident.id}
            </span>
            <SeverityBadge severity={incident.severity || 'Info'} size="md" />
            <RiskScoreGauge score={incident.risk_score} />
            <span
              style={{
                fontSize: '12px',
                fontWeight: 600,
                padding: '2px 8px',
                borderRadius: '4px',
                backgroundColor:
                  incident.status === 'APPROVED'
                    ? 'var(--sev-low-bg)'
                    : incident.status === 'REJECTED'
                    ? 'var(--sev-critical-bg)'
                    : 'var(--bg-app)',
                color:
                  incident.status === 'APPROVED'
                    ? 'var(--sev-low)'
                    : incident.status === 'REJECTED'
                    ? 'var(--sev-critical)'
                    : 'var(--text-secondary)',
              }}
            >
              {incident.status}
            </span>
          </div>
          <h1 style={{ fontSize: '18px', fontWeight: 700, color: 'var(--text-main)', marginBottom: '4px' }}>
            {incident.title}
          </h1>
          <div style={{ fontSize: '12px', color: 'var(--text-secondary)' }}>
            Category: <strong>{incident.threat_category}</strong> &nbsp;|&nbsp;
            Confidence: <strong>{incident.confidence}%</strong> &nbsp;|&nbsp;
            Assessed: {new Date(incident.created_at).toLocaleString()}
          </div>
        </div>

        {/* Quick Review Actions */}
        <div style={{ display: 'flex', gap: '8px' }}>
          <button
            onClick={() => handleReview('approved')}
            disabled={reviewing || incident.status === 'APPROVED'}
            style={{
              display: 'inline-flex',
              alignItems: 'center',
              gap: '6px',
              backgroundColor: 'var(--sev-low-bg)',
              color: 'var(--sev-low)',
              border: '1px solid var(--sev-low-border)',
              padding: '6px 12px',
              borderRadius: '6px',
              fontSize: '12px',
              fontWeight: 600,
            }}
          >
            <CheckCircle size={15} />
            <span>Approve Triage</span>
          </button>
          <button
            onClick={() => handleReview('rejected')}
            disabled={reviewing || incident.status === 'REJECTED'}
            style={{
              display: 'inline-flex',
              alignItems: 'center',
              gap: '6px',
              backgroundColor: 'var(--sev-critical-bg)',
              color: 'var(--sev-critical)',
              border: '1px solid var(--sev-critical-border)',
              padding: '6px 12px',
              borderRadius: '6px',
              fontSize: '12px',
              fontWeight: 600,
            }}
          >
            <XCircle size={15} />
            <span>Reject / Close</span>
          </button>
        </div>
      </div>

      {/* Stepper */}
      <WorkflowStepper currentState={incident.status} />

      {/* Analyst Review Banner if Reviewed */}
      {incident.analyst_review && (
        <div
          style={{
            backgroundColor: incident.analyst_review.status === 'approved' ? 'var(--sev-low-bg)' : 'var(--sev-critical-bg)',
            border: `1px solid ${incident.analyst_review.status === 'approved' ? 'var(--sev-low-border)' : 'var(--sev-critical-border)'}`,
            borderRadius: '6px',
            padding: '10px 16px',
            fontSize: '12px',
            color: incident.analyst_review.status === 'approved' ? 'var(--sev-low)' : 'var(--sev-critical)',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'space-between',
          }}
        >
          <div>
            <strong>Analyst Review Recorded ({incident.analyst_review.status.toUpperCase()}):</strong> {incident.analyst_review.comments}
          </div>
          <div>Reviewed by: {incident.analyst_review.analyst_name}</div>
        </div>
      )}

      {/* Tabs Navigation */}
      <div
        style={{
          display: 'flex',
          borderBottom: '1px solid var(--border-color)',
          gap: '8px',
          backgroundColor: 'var(--bg-surface)',
          padding: '0 16px',
          borderRadius: '8px 8px 0 0',
        }}
      >
        {[
          { id: 'timeline', label: 'Timeline' },
          { id: 'evidence', label: 'Evidence & IOCs' },
          { id: 'classification', label: 'Threat Classification' },
          { id: 'prioritisation', label: 'Prioritisation & Score' },
          { id: 'trace', label: 'Agent Trace' },
          { id: 'report', label: 'Triage Report & Actions' },
        ].map((t) => (
          <button
            key={t.id}
            onClick={() => setActiveTab(t.id as any)}
            style={{
              padding: '12px 14px',
              border: 'none',
              borderBottom: activeTab === t.id ? '2px solid var(--primary-navy)' : '2px solid transparent',
              background: 'none',
              color: activeTab === t.id ? 'var(--primary-navy)' : 'var(--text-secondary)',
              fontWeight: activeTab === t.id ? 700 : 500,
              fontSize: '13px',
              cursor: 'pointer',
            }}
          >
            {t.label}
          </button>
        ))}
      </div>

      {/* Tab Contents */}
      <div
        style={{
          backgroundColor: 'var(--bg-surface)',
          border: '1px solid var(--border-color)',
          borderRadius: '0 0 8px 8px',
          padding: '20px',
        }}
      >
        {/* Tab 1: Timeline */}
        {activeTab === 'timeline' && (
          <div>
            <h3 style={{ fontSize: '15px', fontWeight: 600, color: 'var(--primary-navy)', marginBottom: '12px' }}>
              Correlated Event Timeline
            </h3>
            {report?.timeline && report.timeline.length > 0 ? (
              <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '12px' }}>
                <thead>
                  <tr style={{ backgroundColor: 'var(--bg-app)', borderBottom: '1px solid var(--border-color)', textAlign: 'left' }}>
                    <th style={{ padding: '8px 10px' }}>Timestamp</th>
                    <th style={{ padding: '8px 10px' }}>Source</th>
                    <th style={{ padding: '8px 10px' }}>Event ID</th>
                    <th style={{ padding: '8px 10px' }}>Telemetry Message</th>
                  </tr>
                </thead>
                <tbody>
                  {report.timeline.map((item, idx) => (
                    <tr key={idx} style={{ borderBottom: '1px solid var(--border-color)' }}>
                      <td style={{ padding: '8px 10px', whiteSpace: 'nowrap', fontFamily: 'var(--font-mono)' }}>
                        {item.timestamp}
                      </td>
                      <td style={{ padding: '8px 10px' }}>
                        <span style={{ padding: '2px 6px', backgroundColor: 'var(--bg-app)', borderRadius: '4px' }}>
                          {item.source}
                        </span>
                      </td>
                      <td style={{ padding: '8px 10px', fontFamily: 'var(--font-mono)' }}>
                        {item.event_id}
                      </td>
                      <td style={{ padding: '8px 10px' }}>{item.description}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            ) : (
              <div style={{ color: 'var(--text-muted)', fontSize: '13px' }}>No timeline events correlated.</div>
            )}
          </div>
        )}

        {/* Tab 2: Evidence & IOCs */}
        {activeTab === 'evidence' && (
          <div>
            <h3 style={{ fontSize: '15px', fontWeight: 600, color: 'var(--primary-navy)', marginBottom: '12px' }}>
              Extracted Indicators & Local Threat Intelligence Matches
            </h3>
            {report?.evidence && report.evidence.length > 0 ? (
              <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '12px' }}>
                <thead>
                  <tr style={{ backgroundColor: 'var(--bg-app)', borderBottom: '1px solid var(--border-color)', textAlign: 'left' }}>
                    <th style={{ padding: '8px 10px' }}>Indicator Value</th>
                    <th style={{ padding: '8px 10px' }}>Type</th>
                    <th style={{ padding: '8px 10px' }}>Reputation</th>
                    <th style={{ padding: '8px 10px' }}>Attributed Threat Actor</th>
                    <th style={{ padding: '8px 10px' }}>Context & Notes</th>
                  </tr>
                </thead>
                <tbody>
                  {report.evidence.map((ev, idx) => (
                    <tr key={idx} style={{ borderBottom: '1px solid var(--border-color)' }}>
                      <td style={{ padding: '8px 10px', fontFamily: 'var(--font-mono)', fontWeight: 600 }}>
                        {ev.value}
                      </td>
                      <td style={{ padding: '8px 10px' }}>{ev.ioc_type}</td>
                      <td style={{ padding: '8px 10px' }}>
                        <span
                          style={{
                            fontWeight: 600,
                            color:
                              ev.reputation === 'malicious'
                                ? 'var(--sev-critical)'
                                : ev.reputation === 'suspicious'
                                ? 'var(--sev-high)'
                                : 'var(--sev-low)',
                          }}
                        >
                          {ev.reputation.toUpperCase()}
                        </span>
                      </td>
                      <td style={{ padding: '8px 10px' }}>
                        {ev.threat_details?.threat_actor || 'Unattributed'}
                      </td>
                      <td style={{ padding: '8px 10px', color: 'var(--text-secondary)' }}>
                        {ev.threat_details?.notes || ev.context}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            ) : (
              <div style={{ color: 'var(--text-muted)', fontSize: '13px' }}>No IOCs detected.</div>
            )}
          </div>
        )}

        {/* Tab 3: Classification */}
        {activeTab === 'classification' && (
          <div style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
            <div>
              <h3 style={{ fontSize: '15px', fontWeight: 600, color: 'var(--primary-navy)', marginBottom: '8px' }}>
                Threat Classification & Reasoning
              </h3>
              <p style={{ fontSize: '13px', color: 'var(--text-main)', lineHeight: 1.6, backgroundColor: 'var(--bg-app)', padding: '14px', borderRadius: '6px' }}>
                {incident.reasoning}
              </p>
            </div>

            <div>
              <h4 style={{ fontSize: '13px', fontWeight: 600, color: 'var(--text-secondary)', marginBottom: '8px' }}>
                MITRE ATT&CK Matrix Mapping
              </h4>
              <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(280px, 1fr))', gap: '12px' }}>
                {(incident.mitre_techniques || []).map((tech) => (
                  <div
                    key={tech.id}
                    style={{
                      border: '1px solid var(--border-color)',
                      borderRadius: '6px',
                      padding: '12px',
                      backgroundColor: 'var(--bg-surface)',
                    }}
                  >
                    <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '6px' }}>
                      <span style={{ fontFamily: 'var(--font-mono)', fontSize: '12px', fontWeight: 700, color: 'var(--accent-steel)' }}>
                        {tech.id}
                      </span>
                      <span style={{ fontSize: '11px', color: 'var(--text-secondary)', fontWeight: 600, textTransform: 'uppercase' }}>
                        {tech.tactic}
                      </span>
                    </div>
                    <div style={{ fontSize: '13px', fontWeight: 600, color: 'var(--text-main)', marginBottom: '4px' }}>
                      {tech.name}
                    </div>
                    <div style={{ fontSize: '11px', color: 'var(--text-secondary)', lineHeight: 1.4 }}>
                      {tech.description}
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </div>
        )}

        {/* Tab 4: Prioritisation & Score */}
        {activeTab === 'prioritisation' && (
          <div style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
            <div
              style={{
                backgroundColor: 'var(--bg-app)',
                border: '1px solid var(--border-color)',
                borderRadius: '6px',
                padding: '16px',
              }}
            >
              <h3 style={{ fontSize: '14px', fontWeight: 700, color: 'var(--primary-navy)', marginBottom: '6px' }}>
                Transparent Mathematical Risk Formula
              </h3>
              <div style={{ fontFamily: 'var(--font-mono)', fontSize: '13px', color: 'var(--text-main)', marginBottom: '12px' }}>
                {incident.score_breakdown?.formula_explanation || 'Risk = 0.35*Category + 0.30*Asset + 0.20*Confidence + 0.15*Volume'}
              </div>

              <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: '12px' }}>
                <div style={{ backgroundColor: 'var(--bg-surface)', padding: '10px', borderRadius: '4px', border: '1px solid var(--border-color)' }}>
                  <div style={{ fontSize: '11px', color: 'var(--text-secondary)' }}>Threat Category (35%)</div>
                  <div style={{ fontSize: '18px', fontWeight: 700, color: 'var(--primary-navy)' }}>
                    {incident.score_breakdown?.category_score || 0}
                  </div>
                </div>
                <div style={{ backgroundColor: 'var(--bg-surface)', padding: '10px', borderRadius: '4px', border: '1px solid var(--border-color)' }}>
                  <div style={{ fontSize: '11px', color: 'var(--text-secondary)' }}>Asset Criticality (30%)</div>
                  <div style={{ fontSize: '18px', fontWeight: 700, color: 'var(--primary-navy)' }}>
                    {incident.score_breakdown?.asset_score || 0}
                  </div>
                </div>
                <div style={{ backgroundColor: 'var(--bg-surface)', padding: '10px', borderRadius: '4px', border: '1px solid var(--border-color)' }}>
                  <div style={{ fontSize: '11px', color: 'var(--text-secondary)' }}>Classifier Confidence (20%)</div>
                  <div style={{ fontSize: '18px', fontWeight: 700, color: 'var(--primary-navy)' }}>
                    {incident.score_breakdown?.confidence_score || 0}%
                  </div>
                </div>
                <div style={{ backgroundColor: 'var(--bg-surface)', padding: '10px', borderRadius: '4px', border: '1px solid var(--border-color)' }}>
                  <div style={{ fontSize: '11px', color: 'var(--text-secondary)' }}>Event Volume (15%)</div>
                  <div style={{ fontSize: '18px', fontWeight: 700, color: 'var(--primary-navy)' }}>
                    {incident.score_breakdown?.volume_score || 0}
                  </div>
                </div>
              </div>
            </div>

            <div>
              <h4 style={{ fontSize: '13px', fontWeight: 600, color: 'var(--text-secondary)', marginBottom: '8px' }}>
                Affected Assets Inventory
              </h4>
              <div style={{ fontSize: '12px', color: 'var(--text-secondary)' }}>
                Target Assets: {incident.affected_assets.join(', ') || 'Internal Host'}
              </div>
            </div>
          </div>
        )}

        {/* Tab 5: Agent Trace */}
        {activeTab === 'trace' && (
          <div>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '12px' }}>
              <h3 style={{ fontSize: '15px', fontWeight: 600, color: 'var(--primary-navy)' }}>
                Multi-Agent Orchestration Trace
              </h3>
              {incident.run && (
                <span style={{ fontSize: '12px', fontFamily: 'var(--font-mono)', color: 'var(--text-secondary)' }}>
                  Run ID: {incident.run.run_id} &nbsp;|&nbsp; Tool Calls: {incident.run.logs_count}
                </span>
              )}
            </div>
            {incident.run?.is_degraded && (
              <div
                style={{
                  padding: '10px 14px',
                  marginBottom: '12px',
                  borderRadius: '6px',
                  backgroundColor: 'var(--sev-high-bg)',
                  border: '1px solid var(--sev-high-border)',
                  color: 'var(--sev-high)',
                  fontSize: '12px',
                  fontWeight: 600,
                }}
              >
                ⚠️ Degraded Execution: {incident.run.error_message}
              </div>
            )}
            <div style={{ display: 'flex', flexDirection: 'column', gap: '10px' }}>
              {(incident.run?.steps && incident.run.steps.length > 0
                ? incident.run.steps
                : [
                    { step_name: 'Log Ingestion & Normalisation', agent_name: 'LogAnalysisAgent', state: 'completed', retry_count: 0 },
                    { step_name: 'Threat Classification & MITRE Mapping', agent_name: 'ThreatClassificationAgent', state: 'completed', retry_count: 0 },
                    { step_name: 'Asset Risk Scoring & Severity Prioritisation', agent_name: 'PrioritisationAgent', state: 'completed', retry_count: 0 },
                    { step_name: 'Triage Report Synthesis & Action Drafting', agent_name: 'ReportGenerationAgent', state: 'completed', retry_count: 0 },
                  ]
              ).map((step: any, i: number) => (
                <div
                  key={i}
                  style={{
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'space-between',
                    padding: '12px',
                    border: '1px solid var(--border-color)',
                    borderRadius: '6px',
                    backgroundColor: 'var(--bg-app)',
                  }}
                >
                  <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
                    <CheckCircle size={16} color={step.state === 'degraded' || step.state === 'failed' ? 'var(--sev-high)' : 'var(--sev-low)'} />
                    <div>
                      <div style={{ fontSize: '13px', fontWeight: 600, color: 'var(--text-main)' }}>
                        {step.step_name} <span style={{ fontWeight: 400, color: 'var(--text-secondary)' }}>({step.agent_name})</span>
                      </div>
                      <div style={{ fontSize: '11px', color: 'var(--text-secondary)' }}>
                        {step.started_at ? `Started: ${new Date(step.started_at).toLocaleTimeString()}` : 'Executed via Orchestrator'}
                        {step.retry_count > 0 && ` • Retries used: ${step.retry_count}`}
                        {step.error && ` • Error: ${step.error}`}
                      </div>
                    </div>
                  </div>
                  <span
                    style={{
                      fontSize: '11px',
                      fontWeight: 600,
                      color: step.state === 'degraded' || step.state === 'failed' ? 'var(--sev-high)' : 'var(--sev-low)',
                      backgroundColor: step.state === 'degraded' || step.state === 'failed' ? 'var(--sev-high-bg)' : 'var(--sev-low-bg)',
                      padding: '2px 8px',
                      borderRadius: '4px',
                      textTransform: 'uppercase',
                    }}
                  >
                    {step.state}
                  </span>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Tab 6: Report */}
        {activeTab === 'report' && (
          <div style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
              <div style={{ fontSize: '14px', fontWeight: 600, color: 'var(--primary-navy)' }}>
                Structured Triage Report (Editable Markdown Draft)
              </div>
              <div style={{ display: 'flex', gap: '8px' }}>
                <button
                  onClick={downloadMarkdown}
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
                  <Download size={14} /> Download .md
                </button>
                <button
                  onClick={openPrintHtml}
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
                  <Printer size={14} /> Print / HTML
                </button>
              </div>
            </div>

            <textarea
              value={editableMarkdown}
              onChange={(e) => setEditableMarkdown(e.target.value)}
              rows={16}
              style={{
                width: '100%',
                fontFamily: 'var(--font-mono)',
                fontSize: '12px',
                padding: '12px',
                borderRadius: '6px',
                border: '1px solid var(--border-color)',
                outline: 'none',
                lineHeight: 1.5,
                backgroundColor: 'var(--bg-app)',
              }}
            />

            {/* Analyst Review Comment Box */}
            <div style={{ display: 'flex', gap: '10px', alignItems: 'center', backgroundColor: 'var(--bg-app)', padding: '12px', borderRadius: '6px', border: '1px solid var(--border-color)' }}>
              <input
                type="text"
                placeholder="Add analyst review notes before approving or rejecting..."
                value={analystComment}
                onChange={(e) => setAnalystComment(e.target.value)}
                style={{
                  flex: 1,
                  padding: '6px 10px',
                  borderRadius: '6px',
                  border: '1px solid var(--border-color)',
                  fontSize: '12px',
                  backgroundColor: 'var(--bg-surface)',
                }}
              />
              <button
                onClick={() => handleReview('approved')}
                disabled={reviewing || incident.status === 'APPROVED'}
                style={{
                  padding: '6px 12px',
                  borderRadius: '6px',
                  border: '1px solid var(--sev-low-border)',
                  backgroundColor: 'var(--sev-low-bg)',
                  color: 'var(--sev-low)',
                  fontSize: '12px',
                  fontWeight: 600,
                }}
              >
                Approve Report
              </button>
              <button
                onClick={() => handleReview('rejected')}
                disabled={reviewing || incident.status === 'REJECTED'}
                style={{
                  padding: '6px 12px',
                  borderRadius: '6px',
                  border: '1px solid var(--sev-critical-border)',
                  backgroundColor: 'var(--sev-critical-bg)',
                  color: 'var(--sev-critical)',
                  fontSize: '12px',
                  fontWeight: 600,
                }}
              >
                Reject Report
              </button>
            </div>

            {/* Recommended Non-Executable Actions Table */}
            <div>
              <h4 style={{ fontSize: '13px', fontWeight: 600, color: 'var(--primary-navy)', marginBottom: '8px' }}>
                Recommended Actions (Requires Explicit Human Approval)
              </h4>
              <div style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
                {(report?.recommended_actions || []).map((act) => (
                  <div
                    key={act.action_id}
                    style={{
                      border: '1px solid var(--border-color)',
                      borderRadius: '6px',
                      padding: '12px',
                      backgroundColor: 'var(--bg-surface)',
                    }}
                  >
                    <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '4px' }}>
                      <span style={{ fontSize: '13px', fontWeight: 700, color: 'var(--primary-navy)' }}>
                        {act.title}
                      </span>
                      <span
                        style={{
                          fontSize: '11px',
                          fontWeight: 700,
                          padding: '2px 8px',
                          borderRadius: '4px',
                          backgroundColor: 'var(--sev-high-bg)',
                          color: 'var(--sev-high)',
                          border: '1px solid var(--sev-high-border)',
                        }}
                      >
                        ⚠️ Human Approval Required
                      </span>
                    </div>
                    <div style={{ fontSize: '12px', color: 'var(--text-secondary)', marginBottom: '6px' }}>
                      {act.description}
                    </div>
                    {act.suggested_command_or_step && (
                      <code
                        style={{
                          display: 'block',
                          fontSize: '11px',
                          fontFamily: 'var(--font-mono)',
                          padding: '6px 8px',
                          backgroundColor: 'var(--bg-app)',
                          borderRadius: '4px',
                        }}
                      >
                        {act.suggested_command_or_step}
                      </code>
                    )}
                  </div>
                ))}
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};
