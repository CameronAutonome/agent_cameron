import React from 'react';
import { MissionForm } from './MissionForm';

const formatDate = (dateString) => {
  if (!dateString) return "";
  const d = new Date(dateString);
  if (isNaN(d.getTime())) return dateString;
  return d.toISOString().replace('T', ' ').substring(0, 19);
};

export function Sidebar({ 
  activeSection, setActiveSection, 
  agents, selectedAgentId, setSelectedAgentId,
  runs, selectedRunId, setSelectedRunId,
  onMissionCreated, onDeleteRun, onError 
}) {
  return (
    <aside className="sidebar">
      <MissionForm onMissionCreated={onMissionCreated} onError={onError} />

      <div className="nav-tabs">
        <button
          onClick={() => setActiveSection("agents")}
          className={`nav-tab ${activeSection === "agents" ? 'active' : ''}`}
        >
          Agents
        </button>
        <button
          onClick={() => setActiveSection("missions")}
          className={`nav-tab ${activeSection === "missions" ? 'active' : ''}`}
        >
          Missions
        </button>
      </div>

      {activeSection === "agents" && (
        <div className="agent-registry">
          <h3>Agent Registry</h3>
          <select
            value={selectedAgentId}
            onChange={(e) => setSelectedAgentId(e.target.value)}
          >
            <option value="">Select an agent...</option>
            {agents.map((agent) => (
              <option key={agent.id} value={agent.id}>{agent.name || agent.id}</option>
            ))}
          </select>
        </div>
      )}

      {activeSection === "missions" && (
        <div className="recent-runs">
          <h3>Recent Runs</h3>
          <div style={{ maxHeight: '400px', overflowY: 'auto' }}>
            {runs.length > 0 ? runs.map((run) => (
              <div
                key={run.id}
                className={`run-item ${run.id === selectedRunId ? 'active' : ''}`}
                onClick={() => setSelectedRunId(run.id)}
              >
                <div style={{ fontWeight: 'bold', fontSize: '12px', marginBottom: '4px' }}>{run.name}</div>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                  <span style={{ fontSize: '10px', opacity: 0.5 }}>{formatDate(run.created_at)}</span>
                  <div style={{ display: 'flex', gap: '4px', alignItems: 'center' }}>
                    <span className={`run-status status-${run.status === 'succeeded' ? 'succeeded' : run.status === 'failed' ? 'failed' : run.status === 'pending_approval' ? 'pending_approval' : 'pending'}`}>
                      {run.status.replace('_', ' ')}
                    </span>
                    <button 
                      onClick={(e) => { e.stopPropagation(); onDeleteRun(run.id); }} 
                      style={{ background: 'transparent', color: '#ef4444', fontSize: '16px', padding: '0 4px', fontWeight: 'bold' }}
                      title="Delete run"
                    >
                      ×
                    </button>
                  </div>
                </div>
              </div>
            )) : <p style={{ color: '#64748b', textAlign: 'center', fontSize: '12px' }}>No runs found</p>}
          </div>
        </div>
      )}
    </aside>
  );
}
