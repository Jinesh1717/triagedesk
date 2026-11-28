const BASE_URL = 'http://127.0.0.1:8000';

export async function fetchApi<T>(endpoint: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${BASE_URL}${endpoint}`, {
    ...options,
    headers: {
      'Content-Type': 'application/json',
      ...options?.headers,
    },
  });

  if (!res.ok) {
    let errorDetail = `HTTP ${res.status}`;
    try {
      const errJson = await res.json();
      errorDetail = errJson.detail || errorDetail;
    } catch {
      // ignore
    }
    throw new Error(errorDetail);
  }

  return res.json();
}

export const api = {
  getHealth: () => fetchApi<{ status: string; simulation_mode: boolean; badge: string; gemini_active: boolean; fault_injection_active: boolean }>('/health'),
  getDashboardStats: () => fetchApi<any>('/stats/dashboard'),
  getAlerts: (filters?: { source?: string; search?: string; limit?: number }) => {
    const params = new URLSearchParams();
    if (filters?.source && filters.source !== 'all') params.append('source', filters.source);
    if (filters?.search) params.append('search', filters.search);
    if (filters?.limit) params.append('limit', String(filters.limit));
    return fetchApi<any[]>(`/alerts?${params.toString()}`);
  },
  ingestAlert: (alert: Record<string, any>) =>
    fetchApi<any>('/alerts/ingest', {
      method: 'POST',
      body: JSON.stringify(alert),
    }),
  getIncidents: (severity?: string, status?: string) => {
    const params = new URLSearchParams();
    if (severity) params.append('severity', severity);
    if (status) params.append('status', status);
    return fetchApi<any[]>(`/incidents?${params.toString()}`);
  },
  getIncidentDetail: (id: string) => fetchApi<any>(`/incidents/${id}`),
  getToolLogs: (filters?: { run_id?: string; tool?: string; agent?: string; status?: string; limit?: number }) => {
    const params = new URLSearchParams();
    if (filters?.run_id) params.append('run_id', filters.run_id);
    if (filters?.tool) params.append('tool', filters.tool);
    if (filters?.agent) params.append('agent', filters.agent);
    if (filters?.status) params.append('status', filters.status);
    if (filters?.limit) params.append('limit', String(filters.limit));
    return fetchApi<any[]>(`/logs/tools?${params.toString()}`);
  },
  startRun: (scenarioId?: string, events?: any[], asyncRun = false) =>
    fetchApi<any>('/runs', {
      method: 'POST',
      body: JSON.stringify({ scenario_id: scenarioId, events, async_run: asyncRun }),
    }),
  loadScenario: (scenarioId: string, autoRun = true) =>
    fetchApi<any>('/demo/load-scenario', {
      method: 'POST',
      body: JSON.stringify({ scenario_id: scenarioId, auto_run: autoRun }),
    }),
  injectFault: (enabled: boolean, toolName = 'threat_intel_lookup', failureCount = 1) =>
    fetchApi<any>('/demo/inject-fault', {
      method: 'POST',
      body: JSON.stringify({ enabled, tool_name: toolName, failure_count: failureCount }),
    }),
  reviewIncident: (id: string, status: 'approved' | 'rejected', analystName: string, comments: string) =>
    fetchApi<any>(`/incidents/${id}/review`, {
      method: 'POST',
      body: JSON.stringify({ status, analyst_name: analystName, comments }),
    }),
  getReportUrl: (id: string, format: 'md' | 'html' = 'md') =>
    `${BASE_URL}/incidents/${id}/report?format=${format}`,
  getAssets: () => fetchApi<Record<string, any>>('/assets'),
  uploadAlerts: async (file: File, autoRun = true) => {
    const formData = new FormData();
    formData.append('file', file);
    const res = await fetch(`${BASE_URL}/alerts/upload?auto_run=${autoRun}`, {
      method: 'POST',
      body: formData,
    });
    if (!res.ok) {
      const err = await res.json().catch(() => ({}));
      throw new Error(err.detail || 'Upload failed');
    }
    return res.json();
  },
};
