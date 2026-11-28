import React, { useState } from 'react';
import { Play, ShieldAlert, Sparkles, AlertTriangle, Bug } from 'lucide-react';
import { api } from '../api/client';

interface Props {
  onRunTriage: () => void;
  isRunning: boolean;
  onScenarioLoaded: (scenarioId: string) => void;
  faultInjectionActive: boolean;
  onToggleFaultInjection: (active: boolean) => void;
}

const SCENARIOS = [
  { id: 'scenario-1-brute-force', name: '1. SSH/RDP Brute Force with Compromise' },
  { id: 'scenario-2-phishing', name: '2. Phishing Email & Credential Harvest' },
  { id: 'scenario-3-malware-c2', name: '3. Malware Execution with C2 Beaconing' },
  { id: 'scenario-4-priv-esc', name: '4. Database Root Privilege Escalation' },
  { id: 'scenario-5-data-exfiltration', name: '5. Off-Hours Large Data Exfiltration' },
  { id: 'scenario-6-benign-scanner', name: '6. Benign IT Vulnerability Scan' },
];

export const TopBar: React.FC<Props> = ({
  onRunTriage,
  isRunning,
  onScenarioLoaded,
  faultInjectionActive,
  onToggleFaultInjection,
}) => {
  const [selectedScenario, setSelectedScenario] = useState('scenario-1-brute-force');
  const [loadingScenario, setLoadingScenario] = useState(false);

  const handleLoadScenario = async () => {
    setLoadingScenario(true);
    try {
      await api.loadScenario(selectedScenario, true);
      onScenarioLoaded(selectedScenario);
    } catch (err: any) {
      alert(`Error loading scenario: ${err.message}`);
    } finally {
      setLoadingScenario(false);
    }
  };

  const handleFaultToggle = async () => {
    const nextState = !faultInjectionActive;
    try {
      await api.injectFault(nextState, 'threat_intel_lookup', 1);
      onToggleFaultInjection(nextState);
    } catch (err: any) {
      alert(`Error toggling fault injection: ${err.message}`);
    }
  };

  return (
    <header
      style={{
        height: '56px',
        backgroundColor: 'var(--bg-surface)',
        borderBottom: '1px solid var(--border-color)',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'space-between',
        padding: '0 24px',
        position: 'sticky',
        top: 0,
        zIndex: 20,
      }}
    >
      {/* Simulation Badge */}
      <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
        <div
          style={{
            display: 'inline-flex',
            alignItems: 'center',
            gap: '6px',
            backgroundColor: '#F1F5F9',
            border: '1px solid #CBD5E1',
            color: '#334155',
            fontSize: '12px',
            fontWeight: 600,
            padding: '4px 10px',
            borderRadius: '6px',
          }}
        >
          <ShieldAlert size={14} color="#64748B" />
          <span>Simulation mode – read-only, no actions executed</span>
        </div>

        {/* Fault Injection demo pill */}
        <button
          onClick={handleFaultToggle}
          title="Toggle simulated tool fault to test retry & fallback"
          style={{
            display: 'inline-flex',
            alignItems: 'center',
            gap: '6px',
            backgroundColor: faultInjectionActive ? 'var(--sev-high-bg)' : 'transparent',
            border: `1px solid ${faultInjectionActive ? 'var(--sev-high-border)' : 'var(--border-color)'}`,
            color: faultInjectionActive ? 'var(--sev-high)' : 'var(--text-secondary)',
            fontSize: '12px',
            fontWeight: 500,
            padding: '4px 10px',
            borderRadius: '6px',
            cursor: 'pointer',
          }}
        >
          <Bug size={14} />
          <span>Fault Injection: <strong>{faultInjectionActive ? 'ON' : 'OFF'}</strong></span>
        </button>
      </div>

      {/* Action Controls */}
      <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
        {/* Scenario Selector */}
        <select
          value={selectedScenario}
          onChange={(e) => setSelectedScenario(e.target.value)}
          disabled={isRunning || loadingScenario}
          style={{
            fontSize: '12px',
            padding: '6px 10px',
            borderRadius: '6px',
            border: '1px solid var(--border-color)',
            backgroundColor: 'var(--bg-surface)',
            color: 'var(--text-main)',
            outline: 'none',
          }}
        >
          {SCENARIOS.map((sc) => (
            <option key={sc.id} value={sc.id}>
              {sc.name}
            </option>
          ))}
        </select>

        {/* Load & Run Scenario button */}
        <button
          onClick={handleLoadScenario}
          disabled={isRunning || loadingScenario}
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
            cursor: isRunning || loadingScenario ? 'not-allowed' : 'pointer',
          }}
        >
          <Sparkles size={14} color="var(--accent-steel)" />
          <span>{loadingScenario ? 'Loading...' : 'Load Scenario'}</span>
        </button>

        {/* Run Triage Main Button */}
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
            cursor: isRunning ? 'not-allowed' : 'pointer',
            boxShadow: '0 1px 2px rgba(0,0,0,0.05)',
          }}
        >
          <Play size={13} fill="#FFFFFF" />
          <span>{isRunning ? 'Triage Running...' : 'Run Triage'}</span>
        </button>
      </div>
    </header>
  );
};
