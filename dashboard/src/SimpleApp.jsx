import React, { useState, useEffect } from "react";

const API_BASE_URL = import.meta.env.API_BASE_URL || "http://localhost:8000";

const formatDate = (dateString) => {
  if (!dateString) return "";
  const d = new Date(dateString);
  if (isNaN(d.getTime())) return dateString;
  
  const year = d.getFullYear();
  const month = String(d.getMonth() + 1).padStart(2, '0');
  const day = String(d.getDate()).padStart(2, '0');
  const hours = String(d.getHours()).padStart(2, '0');
  const minutes = String(d.getMinutes()).padStart(2, '0');
  const seconds = String(d.getSeconds()).padStart(2, '0');
  
  return `${year}-${month}-${day} ${hours}:${minutes}:${seconds}`;
};

export default function SimpleApp() {
  const [message, setMessage] = useState("Loading...");
  const [agents, setAgents] = useState([]);
  const [selectedAgent, setSelectedAgent] = useState(null);
  const [mission, setMission] = useState({ prompt: "", constraints: "" });
  const [runs, setRuns] = useState([]);
  const [error, setError] = useState("");
  const [submitting, setSubmitting] = useState(false);

  useEffect(() => {
    async function loadData() {
      try {
        console.log("Testing API connection...");
        
        // Test basic health check
        const healthResponse = await fetch(`${API_BASE_URL}/api/health`);
        console.log("Health check:", healthResponse.status);
        
        // Test agents endpoint
        const agentsResponse = await fetch(`${API_BASE_URL}/api/agents`);
        if (agentsResponse.ok) {
          const agentsData = await agentsResponse.json();
          console.log("Agents loaded:", agentsData);
          setAgents(agentsData);
          setMessage("Dashboard loaded successfully!");
        } else {
          throw new Error(`Failed to load agents: ${agentsResponse.status}`);
        }
      } catch (err) {
        console.error("API Error:", err);
        setError(`Error: ${err.message}`);
        setMessage("Failed to connect to backend");
      }
    }

    loadData();
  }, []);

  const [selectedRun, setSelectedRun] = useState(null);

  async function loadRuns() {
    try {
      const response = await fetch(`${API_BASE_URL}/api/runs`);
      if (response.ok) {
        const runsData = await response.json();
        setRuns(runsData);
        
        // If a run is selected, refresh its details too
        if (selectedRun) {
          const detailResponse = await fetch(`${API_BASE_URL}/api/runs/${selectedRun.id}`);
          if (detailResponse.ok) {
            setSelectedRun(await detailResponse.json());
          }
        }
      }
    } catch (err) {
      console.error("Failed to load runs:", err);
    }
  }

  useEffect(() => {
    loadRuns();
    const interval = setInterval(loadRuns, 3000); // Refresh runs more frequently
    return () => clearInterval(interval);
  }, [selectedRun?.id]); // Re-run effect if selected run changes

  async function selectRun(run) {
    try {
      const response = await fetch(`${API_BASE_URL}/api/runs/${run.id}`);
      if (response.ok) {
        setSelectedRun(await response.json());
      } else {
        setSelectedRun(run); // Fallback to basic info
      }
    } catch (err) {
      setSelectedRun(run);
    }
  }

  async function submitMission() {
    if (!selectedAgent || !mission.prompt.trim()) {
      setError("Please select an agent and enter a prompt");
      return;
    }

    setSubmitting(true);
    setError("");

    try {
      const response = await fetch(`${API_BASE_URL}/api/missions`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          workflow: "nostra_oracle",
          inputs: {
            prompt: mission.prompt,
            constraints: mission.constraints,
          },
        }),
      });

      if (response.ok) {
        const result = await response.json();
        setMessage(`Mission submitted: ${result.id}`);
        setMission({ prompt: "", constraints: "" });
        selectRun(result); // Automatically select the new run
        loadRuns(); // Refresh runs list
      } else {
        const errData = await response.json().catch(() => ({}));
        throw new Error(errData.detail || `Mission submission failed: ${response.status}`);
      }
    } catch (err) {
      setError(`Mission error: ${err.message}`);
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <div style={{
      background: '#1a1f2e',
      color: '#f5f7ff',
      minHeight: '100vh',
      padding: '20px',
      fontFamily: 'Arial, sans-serif'
    }}>
      <header style={{ marginBottom: '30px' }}>
        <h1 style={{ margin: 0, fontSize: '2rem', color: '#22d3ee' }}>
          Cameron Mission Control
        </h1>
        <p style={{ margin: '6px 0 0', color: '#97a2bc' }}>
          Simple Dashboard - Manage agents and run workflows locally
        </p>
      </header>

      {error && (
        <div style={{
          background: 'rgba(180, 45, 45, 0.25)',
          border: '1px solid rgba(235, 92, 92, 0.45)',
          borderRadius: '8px',
          padding: '10px 12px',
          marginBottom: '20px'
        }}>
          <strong>Error:</strong> {error}
        </div>
      )}

      <main style={{
        display: 'grid',
        gridTemplateColumns: '1fr 1fr',
        gap: '20px'
      }}>
        <section style={{
          background: 'rgba(18, 22, 31, 0.85)',
          border: '1px solid rgba(72, 81, 103, 0.45)',
          borderRadius: '14px',
          padding: '20px'
        }}>
          <h2 style={{ marginTop: 0, color: '#f5f7ff' }}>Agent Registry</h2>
          <div style={{ marginBottom: '15px' }}>
            <strong>Status:</strong> {message}
          </div>
          
          <div>
            <h3 style={{ color: '#9eb0cf' }}>Available Agents ({agents.length}):</h3>
            {agents.length > 0 ? (
              <ul style={{ listStyle: 'none', padding: 0 }}>
                {agents.map(agent => (
                  <li 
                    key={agent.id} 
                    onClick={() => setSelectedAgent(agent)}
                    style={{
                      background: selectedAgent?.id === agent.id ? '#22d3ee' : '#131928',
                      border: selectedAgent?.id === agent.id ? '2px solid #22d3ee' : '1px solid rgba(84, 95, 120, 0.5)',
                      borderRadius: '8px',
                      padding: '10px',
                      marginBottom: '8px',
                      color: selectedAgent?.id === agent.id ? '#001018' : '#e9efff',
                      cursor: 'pointer',
                      transition: 'all 0.2s ease'
                    }}
                  >
                    <strong>{agent.name || agent.id}</strong>
                    <div style={{ fontSize: '12px', color: selectedAgent?.id === agent.id ? '#001018' : '#b8c3dc', marginTop: '5px' }}>
                      {agent.description}
                    </div>
                    <div style={{ fontSize: '11px', color: selectedAgent?.id === agent.id ? '#001018' : '#9eb0cf', marginTop: '3px' }}>
                      Tools: {(agent.tools || []).join(", ") || "None"}
                    </div>
                  </li>
                ))}
              </ul>
            ) : (
              <p style={{ color: '#97a2bc' }}>No agents loaded</p>
            )}

            {selectedAgent && (
              <div style={{
                marginTop: '20px',
                padding: '15px',
                background: 'rgba(34, 211, 238, 0.1)',
                border: '1px solid #22d3ee',
                borderRadius: '8px'
              }}>
                <h4 style={{ margin: '0 0 10px 0', color: '#22d3ee' }}>
                  Selected Agent: {selectedAgent.name || selectedAgent.id}
                </h4>
                <div style={{ fontSize: '12px', color: '#b8c3dc' }}>
                  {selectedAgent.description}
                </div>
              </div>
            )}
          </div>
        </section>

        <section style={{
          background: 'rgba(18, 22, 31, 0.85)',
          border: '1px solid rgba(72, 81, 103, 0.45)',
          borderRadius: '14px',
          padding: '20px'
        }}>
          <h2 style={{ marginTop: 0, color: '#f5f7ff' }}>Mission Control</h2>
          
          {selectedAgent ? (
            <div style={{ marginBottom: '20px' }}>
              <h3 style={{ color: '#22d3ee', marginBottom: '10px' }}>
                Create Mission for {selectedAgent.name || selectedAgent.id}
              </h3>
              
              <div style={{ marginBottom: '15px' }}>
                <label style={{ display: 'block', marginBottom: '5px', color: '#9eb0cf' }}>
                  Mission Prompt:
                </label>
                <textarea
                  value={mission.prompt}
                  onChange={(e) => setMission({...mission, prompt: e.target.value})}
                  placeholder="Enter your mission prompt here..."
                  style={{
                    width: '100%',
                    minHeight: '80px',
                    padding: '10px',
                    background: '#0f1320',
                    border: '1px solid rgba(92, 106, 133, 0.5)',
                    borderRadius: '8px',
                    color: '#f5f7ff',
                    fontFamily: 'Consolas, Monaco, monospace',
                    resize: 'vertical'
                  }}
                />
              </div>

              <div style={{ marginBottom: '15px' }}>
                <label style={{ display: 'block', marginBottom: '5px', color: '#9eb0cf' }}>
                  Constraints (optional):
                </label>
                <textarea
                  value={mission.constraints}
                  onChange={(e) => setMission({...mission, constraints: e.target.value})}
                  placeholder="Any constraints or special instructions..."
                  style={{
                    width: '100%',
                    minHeight: '60px',
                    padding: '10px',
                    background: '#0f1320',
                    border: '1px solid rgba(92, 106, 133, 0.5)',
                    borderRadius: '8px',
                    color: '#f5f7ff',
                    fontFamily: 'Consolas, Monaco, monospace',
                    resize: 'vertical'
                  }}
                />
              </div>

              <button
                onClick={submitMission}
                disabled={submitting || !mission.prompt.trim()}
                style={{
                  background: submitting ? '#666' : 'linear-gradient(90deg, #0ea5e9 0%, #22d3ee 100%)',
                  color: '#001018',
                  fontWeight: '700',
                  border: 'none',
                  borderRadius: '8px',
                  padding: '12px 20px',
                  cursor: submitting ? 'not-allowed' : 'pointer',
                  fontSize: '14px'
                }}
              >
                {submitting ? 'Submitting Mission...' : 'Submit Mission'}
              </button>
            </div>
          ) : (
            <div style={{ color: '#97a2bc', textAlign: 'center', padding: '20px' }}>
              Please select an agent to create a mission
            </div>
          )}

          <div style={{ marginTop: '30px' }}>
            <h3 style={{ color: '#f5f7ff', marginBottom: '15px' }}>
              Recent Runs ({runs.length})
            </h3>
            {runs.length > 0 ? (
              <div style={{ maxHeight: '300px', overflow: 'auto', marginBottom: '20px' }}>
                {runs.map(run => (
                  <div 
                    key={run.id} 
                    onClick={() => selectRun(run)}
                    style={{
                      background: selectedRun?.id === run.id ? 'rgba(34, 211, 238, 0.15)' : '#131928',
                      border: selectedRun?.id === run.id ? '1px solid #22d3ee' : '1px solid rgba(84, 95, 120, 0.5)',
                      borderRadius: '8px',
                      padding: '10px',
                      marginBottom: '8px',
                      color: '#e9efff',
                      cursor: 'pointer'
                    }}
                  >
                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                      <strong>{run.workflow}</strong>
                      <span style={{
                        background: run.status === 'succeeded' ? '#10b981' : 
                                   run.status === 'failed' ? '#ef4444' : '#f59e0b',
                        color: 'white',
                        padding: '2px 8px',
                        borderRadius: '4px',
                        fontSize: '11px'
                      }}>
                        {run.status}
                      </span>
                    </div>
                    <div style={{ fontSize: '11px', color: '#b8c3dc', marginTop: '5px' }}>
                      ID: {run.id.substring(0, 8)}... | {formatDate(run.created_at)}
                    </div>
                  </div>
                ))}
              </div>
            ) : (
              <p style={{ color: '#97a2bc' }}>No runs yet</p>
            )}

            {selectedRun && (
              <div style={{
                background: '#0f172a',
                border: '1px solid #334155',
                borderRadius: '10px',
                padding: '15px',
                marginTop: '10px'
              }}>
                <h4 style={{ margin: '0 0 10px 0', color: '#22d3ee', display: 'flex', justifyContent: 'space-between' }}>
                  Run Details
                  <button 
                    onClick={() => setSelectedRun(null)}
                    style={{ background: 'none', border: 'none', color: '#64748b', cursor: 'pointer' }}
                  >✕</button>
                </h4>
                
                <div style={{ fontSize: '12px', marginBottom: '10px' }}>
                  <strong>ID:</strong> {selectedRun.id}<br/>
                  <strong>Status:</strong> <span style={{ color: selectedRun.status === 'succeeded' ? '#10b981' : selectedRun.status === 'failed' ? '#ef4444' : '#f59e0b' }}>{selectedRun.status}</span>
                </div>

                {selectedRun.error && (
                  <div style={{ 
                    background: 'rgba(239, 68, 68, 0.1)', 
                    border: '1px solid #ef4444', 
                    color: '#fca5a5',
                    padding: '8px',
                    borderRadius: '6px',
                    fontSize: '12px',
                    marginBottom: '10px'
                  }}>
                    <strong>Error:</strong> {selectedRun.error}
                  </div>
                )}

                <div style={{ marginBottom: '10px' }}>
                  <strong style={{ fontSize: '12px', color: '#94a3b8' }}>Logs:</strong>
                  <pre style={{
                    background: '#000',
                    color: '#adbac7',
                    padding: '10px',
                    borderRadius: '6px',
                    fontSize: '11px',
                    maxHeight: '150px',
                    overflow: 'auto',
                    marginTop: '5px',
                    whiteSpace: 'pre-wrap'
                  }}>
                    {selectedRun.log || "No logs available"}
                  </pre>
                </div>
              </div>
            )}
          </div>

          <div style={{ marginTop: '20px', padding: '15px', background: 'rgba(0, 0, 0, 0.2)', borderRadius: '8px' }}>
            <h4 style={{ margin: '0 0 10px 0', color: '#b8c3dc' }}>System Status</h4>
            <div style={{ fontSize: '12px', color: '#b8c3dc' }}>
              <p><strong>Frontend:</strong> Running ✅</p>
              <p><strong>Backend:</strong> {error ? '❌ Disconnected' : '✅ Connected'}</p>
              <p><strong>API Base URL:</strong> {API_BASE_URL}</p>
            </div>
          </div>
        </section>
      </main>
    </div>
  );
}
