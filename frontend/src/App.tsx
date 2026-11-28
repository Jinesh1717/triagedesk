import React, { useState, useEffect } from 'react';
import { api } from './api/client';
import { Incident, DashboardStats } from './types';
import { Sidebar } from './components/Sidebar';
import { TopBar } from './components/TopBar';
import { DashboardPage } from './pages/DashboardPage';
import { AlertQueuePage } from './pages/AlertQueuePage';
import { IncidentsPage } from './pages/IncidentsPage';
import { IncidentDetailPage } from './pages/IncidentDetailPage';
import { ToolLogsPage } from './pages/ToolLogsPage';
import { ReportsPage } from './pages/ReportsPage';
import { SettingsPage } from './pages/SettingsPage';
import { CheckCircle2, AlertTriangle, X } from 'lucide-react';

export const App: React.FC = () => {
  const [currentTab, setCurrentTab] = useState<string>('dashboard');
  const [selectedIncidentId, setSelectedIncidentId] = useState<string | null>(null);
  const [stats, setStats] = useState<DashboardStats | null>(null);
  const [incidents, setIncidents] = useState<Incident[]>([]);
  const [isRunning, setIsRunning] = useState<boolean>(false);
  const [faultInjectionActive, setFaultInjectionActive] = useState<boolean>(false);
  const [activeToast, setActiveToast] = useState<{ title: string; message: string; type: 'success' | 'warning' } | null>(null);

  useEffect(() => {
    loadData();
    // Check initial health/fault injection state
    api.getHealth().then((h) => {
      setFaultInjectionActive(h.fault_injection_active);
    }).catch(console.error);
  }, []);

  const loadData = async () => {
    try {
      const [statsData, incidentsData] = await Promise.all([
        api.getDashboardStats().catch(() => null),
        api.getIncidents().catch(() => []),
      ]);
      setStats(statsData);
      setIncidents(incidentsData);
    } catch (err) {
      console.error('Error refreshing state:', err);
    }
  };

  const handleSelectIncident = (id: string) => {
    setSelectedIncidentId(id);
    setCurrentTab('detail');
  };

  const handleRunTriage = async () => {
    setIsRunning(true);
    setActiveToast({
      title: 'Triage Run In Progress',
      message: 'Multi-agent system is analysing logs and classifying threats...',
      type: 'warning',
    });

    try {
      const result = await api.startRun(undefined, undefined, true);
      const runId = result.run?.run_id;

      // Stream live events via SSE
      if (runId && window.EventSource) {
        const es = new EventSource(`http://127.0.0.1:8000/stream/${runId}`);
        es.onmessage = (event) => {
          try {
            const parsed = JSON.parse(event.data);
            if (parsed.event === 'state_changed') {
              setActiveToast({
                title: 'Triage Pipeline Running',
                message: `Current stage: ${parsed.state}`,
                type: 'warning',
              });
            }
            if (parsed.event === 'triage_complete') {
              es.close();
              setIsRunning(false);
              loadData();
              const inc = parsed.incident || result.incident;
              setActiveToast({
                title: 'Triage Completed',
                message: `Incident ${inc?.id} classified as ${inc?.threat_category} (${inc?.severity}).`,
                type: 'success',
              });
              if (inc?.id) {
                handleSelectIncident(inc.id);
              }
            }
          } catch {
            // ignore
          }
        };
        es.onerror = () => {
          es.close();
          setIsRunning(false);
          loadData();
        };
      } else {
        setIsRunning(false);
        loadData();
        if (result.incident?.id) {
          handleSelectIncident(result.incident.id);
        }
      }
    } catch (err: any) {
      setIsRunning(false);
      alert(`Triage execution failed: ${err.message}`);
    }
  };

  const handleScenarioLoaded = async (scenarioId: string) => {
    await loadData();
    const updatedIncidents = await api.getIncidents().catch(() => []);
    setIncidents(updatedIncidents);
    if (updatedIncidents.length > 0) {
      handleSelectIncident(updatedIncidents[0].id);
    }
  };

  return (
    <div style={{ display: 'flex', minHeight: '100vh', backgroundColor: 'var(--bg-app)' }}>
      {/* Sidebar Navigation */}
      <Sidebar
        currentTab={currentTab === 'detail' ? 'incidents' : currentTab}
        onSelectTab={(tab) => {
          setCurrentTab(tab);
          setSelectedIncidentId(null);
        }}
        openCriticalCount={stats?.critical_open || 0}
      />

      {/* Main Workspace Area */}
      <div style={{ flex: 1, display: 'flex', flexDirection: 'column', minWidth: 0 }}>
        {/* Top Header Bar */}
        <TopBar
          onRunTriage={handleRunTriage}
          isRunning={isRunning}
          onScenarioLoaded={handleScenarioLoaded}
          faultInjectionActive={faultInjectionActive}
          onToggleFaultInjection={(active) => setFaultInjectionActive(active)}
        />

        {/* Viewport Content */}
        <main style={{ padding: '24px 32px', flex: 1, overflowY: 'auto' }}>
          {currentTab === 'dashboard' && (
            <DashboardPage
              stats={stats}
              incidents={incidents}
              onSelectIncident={handleSelectIncident}
              onNavigateToIncidents={() => setCurrentTab('incidents')}
            />
          )}

          {currentTab === 'alerts' && (
            <AlertQueuePage onRunTriage={handleRunTriage} isRunning={isRunning} />
          )}

          {currentTab === 'incidents' && (
            <IncidentsPage incidents={incidents} onSelectIncident={handleSelectIncident} />
          )}

          {currentTab === 'detail' && selectedIncidentId && (
            <IncidentDetailPage
              incidentId={selectedIncidentId}
              onBack={() => {
                setCurrentTab('incidents');
                setSelectedIncidentId(null);
              }}
            />
          )}

          {currentTab === 'tool_logs' && <ToolLogsPage />}

          {currentTab === 'reports' && (
            <ReportsPage incidents={incidents} onSelectIncident={handleSelectIncident} />
          )}

          {currentTab === 'settings' && (
            <SettingsPage
              faultInjectionActive={faultInjectionActive}
              onToggleFaultInjection={async (active) => {
                try {
                  await api.injectFault(active, 'threat_intel_lookup', 1);
                  setFaultInjectionActive(active);
                } catch (err: any) {
                  alert(`Error toggling fault injection: ${err.message}`);
                }
              }}
            />
          )}
        </main>
      </div>

      {/* Active Toast Notification */}
      {activeToast && (
        <div
          style={{
            position: 'fixed',
            bottom: '24px',
            right: '24px',
            backgroundColor: 'var(--bg-surface)',
            border: '1px solid var(--border-color)',
            borderRadius: '8px',
            padding: '14px 18px',
            boxShadow: '0 4px 16px rgba(0,0,0,0.1)',
            display: 'flex',
            alignItems: 'center',
            gap: '12px',
            zIndex: 9999,
            maxWidth: '380px',
          }}
        >
          {activeToast.type === 'success' ? (
            <CheckCircle2 size={20} color="var(--sev-low)" />
          ) : (
            <AlertTriangle size={20} color="var(--sev-high)" />
          )}
          <div style={{ flex: 1 }}>
            <div style={{ fontSize: '13px', fontWeight: 700, color: 'var(--text-main)' }}>
              {activeToast.title}
            </div>
            <div style={{ fontSize: '12px', color: 'var(--text-secondary)' }}>
              {activeToast.message}
            </div>
          </div>
          <button
            onClick={() => setActiveToast(null)}
            style={{ background: 'none', border: 'none', cursor: 'pointer', padding: '2px' }}
          >
            <X size={14} color="var(--text-muted)" />
          </button>
        </div>
      )}
    </div>
  );
};

export default App;
