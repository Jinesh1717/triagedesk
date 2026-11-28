import React, { useState, useEffect } from 'react';
import { api } from '../api/client';
import { ShieldCheck, Cpu, Bug, Server } from 'lucide-react';

interface Props {
  faultInjectionActive: boolean;
  onToggleFaultInjection: (active: boolean) => void;
}

export const SettingsPage: React.FC<Props> = ({ faultInjectionActive, onToggleFaultInjection }) => {
  const [assets, setAssets] = useState<Record<string, any>>({});
  const [health, setHealth] = useState<any>(null);

  useEffect(() => {
    api.getAssets().then(setAssets).catch(console.error);
    api.getHealth().then(setHealth).catch(console.error);
  }, []);

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
      <div>
        <h1 style={{ fontSize: '20px', fontWeight: 700, color: 'var(--primary-navy)' }}>
          System Configuration & Safety Architecture
        </h1>
        <p style={{ fontSize: '13px', color: 'var(--text-secondary)' }}>
          Enterprise guardrails, deterministic offline LLM providers, and simulated asset inventory.
        </p>
      </div>

      {/* Safety Guardrails Card */}
      <div
        style={{
          backgroundColor: 'var(--bg-surface)',
          border: '1px solid var(--border-color)',
          borderRadius: '8px',
          padding: '20px',
        }}
      >
        <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '12px' }}>
          <ShieldCheck size={20} color="var(--sev-low)" />
          <h2 style={{ fontSize: '15px', fontWeight: 600, color: 'var(--primary-navy)' }}>
            Mandatory Safety Guardrails (Enforced in Code)
          </h2>
        </div>

        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(2, 1fr)', gap: '12px', fontSize: '13px' }}>
          <div style={{ padding: '12px', backgroundColor: 'var(--bg-app)', borderRadius: '6px' }}>
            <strong>🛡️ Read-Only Simulation Sandbox:</strong>
            <p style={{ fontSize: '12px', color: 'var(--text-secondary)', marginTop: '4px' }}>
              The system operates strictly on simulated RFC 5737 IPs and example.com domains. No active exploitation, port scanning, process killing, or IP blocking can ever occur.
            </p>
          </div>

          <div style={{ padding: '12px', backgroundColor: 'var(--bg-app)', borderRadius: '6px' }}>
            <strong>🚫 No Action Executor:</strong>
            <p style={{ fontSize: '12px', color: 'var(--text-secondary)', marginTop: '4px' }}>
              An action executor does not exist in the codebase. All generated containment proposals carry a mandatory <code>requires_human_approval: true</code> flag.
            </p>
          </div>

          <div style={{ padding: '12px', backgroundColor: 'var(--bg-app)', borderRadius: '6px' }}>
            <strong>🔒 Prompt-Injection & XSS Safety:</strong>
            <p style={{ fontSize: '12px', color: 'var(--text-secondary)', marginTop: '4px' }}>
              All ingested telemetry messages are escaped (HTML sanitized) and isolated as untrusted data strings.
            </p>
          </div>

          <div style={{ padding: '12px', backgroundColor: 'var(--bg-app)', borderRadius: '6px' }}>
            <strong>🌐 Zero Outbound Egress:</strong>
            <p style={{ fontSize: '12px', color: 'var(--text-secondary)', marginTop: '4px' }}>
              Threat intel queries and MITRE lookups are serviced completely offline via local JSON stores with no external internet queries.
            </p>
          </div>
        </div>
      </div>

      {/* LLM & Fault Demo Settings */}
      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '16px' }}>
        <div
          style={{
            backgroundColor: 'var(--bg-surface)',
            border: '1px solid var(--border-color)',
            borderRadius: '8px',
            padding: '20px',
          }}
        >
          <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '12px' }}>
            <Cpu size={18} color="var(--primary-navy)" />
            <h3 style={{ fontSize: '14px', fontWeight: 600, color: 'var(--primary-navy)' }}>
              LLM Provider Configuration
            </h3>
          </div>
          <div style={{ fontSize: '13px', lineHeight: 1.6 }}>
            <div>Active Provider: <strong>{health?.gemini_active ? 'GeminiProvider (with RuleBased fallback)' : 'RuleBasedProvider (100% Offline)'}</strong></div>
            <div style={{ fontSize: '12px', color: 'var(--text-secondary)', marginTop: '4px' }}>
              Deterministic threat pattern extraction and risk scoring works completely offline without any API key.
            </div>
          </div>
        </div>

        <div
          style={{
            backgroundColor: 'var(--bg-surface)',
            border: '1px solid var(--border-color)',
            borderRadius: '8px',
            padding: '20px',
          }}
        >
          <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '12px' }}>
            <Bug size={18} color="var(--sev-high)" />
            <h3 style={{ fontSize: '14px', fontWeight: 600, color: 'var(--primary-navy)' }}>
              Fault Injection Demonstration Toggle
            </h3>
          </div>
          <p style={{ fontSize: '12px', color: 'var(--text-secondary)', marginBottom: '12px' }}>
            Simulates tool failure during threat intelligence lookup to demonstrate automated retry with exponential backoff and degraded state continuation.
          </p>
          <button
            onClick={() => onToggleFaultInjection(!faultInjectionActive)}
            style={{
              padding: '6px 14px',
              fontSize: '12px',
              fontWeight: 600,
              borderRadius: '6px',
              border: `1px solid ${faultInjectionActive ? 'var(--sev-high-border)' : 'var(--border-color)'}`,
              backgroundColor: faultInjectionActive ? 'var(--sev-high-bg)' : 'var(--bg-app)',
              color: faultInjectionActive ? 'var(--sev-high)' : 'var(--text-main)',
            }}
          >
            Fault Injection: {faultInjectionActive ? 'ACTIVE (Will Fail & Retry)' : 'DISABLED'}
          </button>
        </div>
      </div>

      {/* Asset Inventory Table */}
      <div
        style={{
          backgroundColor: 'var(--bg-surface)',
          border: '1px solid var(--border-color)',
          borderRadius: '8px',
          padding: '20px',
        }}
      >
        <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '12px' }}>
          <Server size={18} color="var(--primary-navy)" />
          <h3 style={{ fontSize: '14px', fontWeight: 600, color: 'var(--primary-navy)' }}>
            Simulated Corporate Asset Inventory
          </h3>
        </div>

        <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '12px' }}>
          <thead>
            <tr style={{ backgroundColor: 'var(--bg-app)', borderBottom: '1px solid var(--border-color)', textAlign: 'left' }}>
              <th style={{ padding: '8px 10px' }}>Asset ID</th>
              <th style={{ padding: '8px 10px' }}>Hostname</th>
              <th style={{ padding: '8px 10px' }}>Internal IP</th>
              <th style={{ padding: '8px 10px' }}>Criticality</th>
              <th style={{ padding: '8px 10px' }}>Owner</th>
              <th style={{ padding: '8px 10px' }}>Description</th>
            </tr>
          </thead>
          <tbody>
            {Object.values(assets).map((a: any) => (
              <tr key={a.id} style={{ borderBottom: '1px solid var(--border-color)' }}>
                <td style={{ padding: '8px 10px', fontFamily: 'var(--font-mono)', fontWeight: 600 }}>{a.id}</td>
                <td style={{ padding: '8px 10px' }}>{a.hostname}</td>
                <td style={{ padding: '8px 10px', fontFamily: 'var(--font-mono)' }}>{a.ip}</td>
                <td style={{ padding: '8px 10px', fontWeight: 600 }}>{a.criticality}</td>
                <td style={{ padding: '8px 10px' }}>{a.owner}</td>
                <td style={{ padding: '8px 10px', color: 'var(--text-secondary)' }}>{a.description}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
};
