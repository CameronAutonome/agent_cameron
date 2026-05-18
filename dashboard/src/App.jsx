import React, { useState, useEffect } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { api } from "./api";
import { Sidebar } from "./components/Sidebar";
import { AgentEditor } from "./components/AgentEditor";
import { RunDetails } from "./components/RunDetails";

export default function App() {
  const queryClient = useQueryClient();
  const [selectedAgentId, setSelectedAgentId] = useState("");
  const [selectedRunId, setSelectedRunId] = useState("");
  const [activeSection, setActiveSection] = useState("agents");
  const [agentContent, setAgentContent] = useState("");
  const [agentMeta, setAgentMeta] = useState(null);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");

  // Queries
  const { data: agents = [], isLoading: loadingAgents } = useQuery({
    queryKey: ["agents"],
    queryFn: api.getAgents,
  });

  const { data: runs = [] } = useQuery({
    queryKey: ["runs"],
    queryFn: api.getRuns,
    refetchInterval: 5000,
  });

  // Automatically select first agent if none selected
  useEffect(() => {
    if (!selectedAgentId && agents.length > 0) {
      setSelectedAgentId(agents[0].id);
    }
  }, [agents, selectedAgentId]);

  // Load agent details when selected
  useEffect(() => {
    if (selectedAgentId) {
      api.getAgent(selectedAgentId).then(data => {
        setAgentMeta(data.parsed);
        setAgentContent(data.content);
      }).catch(err => setError(err.message));
    }
  }, [selectedAgentId]);

  // Mutations
  const updateAgentMutation = useMutation({
    mutationFn: ({ id, content }) => api.updateAgent(id, content),
    onSuccess: (data) => {
      setNotice(`Saved successfully. Backup: ${data.backup_path}`);
      queryClient.invalidateQueries(["agents"]);
    },
    onError: (err) => setError(err.message)
  });

  const deleteRunMutation = useMutation({
    mutationFn: api.deleteRun,
    onSuccess: () => {
      setNotice("Run deleted successfully");
      queryClient.invalidateQueries(["runs"]);
      if (selectedRunId) setSelectedRunId("");
    },
    onError: (err) => setError(err.message)
  });

  const handleSaveAgent = () => {
    setError("");
    setNotice("");
    updateAgentMutation.mutate({ id: selectedAgentId, content: agentContent });
  };

  const handleDeleteRun = (id) => {
    if (window.confirm("Are you sure you want to delete this run?")) {
      deleteRunMutation.mutate(id);
    }
  };

  const handleMissionCreated = (data) => {
    setNotice(`Mission "${data.name}" created!`);
    queryClient.invalidateQueries(["runs"]);
    setSelectedRunId(data.id);
    setActiveSection("missions");
  };

  if (loadingAgents && agents.length === 0) {
    return <div className="app-shell" style={{ textAlign: 'center', marginTop: '100px' }}><h1>Loading...</h1></div>;
  }

  return (
    <div className="app-shell">
      <header className="topbar">
        <div>
          <h1>Cameron Mission Control</h1>
          <p>Modular Agent Orchestration Dashboard</p>
        </div>
        <div style={{ textAlign: 'right', fontSize: '12px', color: '#94a3b8' }}>
          Backend: <span style={{ color: '#10b981' }}>{api.baseUrl}</span>
        </div>
      </header>

      {(error || notice) && (
        <div className="alerts">
          {error && <div className="alert alert-error"><strong>Error:</strong> {error}</div>}
          {notice && <div className="alert alert-ok"><strong>Notice:</strong> {notice}</div>}
        </div>
      )}

      <main className="main-content">
        <Sidebar 
          activeSection={activeSection}
          setActiveSection={setActiveSection}
          agents={agents}
          selectedAgentId={selectedAgentId}
          setSelectedAgentId={setSelectedAgentId}
          runs={runs}
          selectedRunId={selectedRunId}
          setSelectedRunId={setSelectedRunId}
          onMissionCreated={handleMissionCreated}
          onDeleteRun={handleDeleteRun}
          onError={setError}
        />

        <div className="content-area">
          {activeSection === "agents" ? (
            <AgentEditor 
              agentId={selectedAgentId}
              agentContent={agentContent}
              setAgentContent={setAgentContent}
              agentMeta={agentMeta}
              saving={updateAgentMutation.isLoading}
              onSave={handleSaveAgent}
            />
          ) : (
            <RunDetails 
              runId={selectedRunId}
              onError={setError}
            />
          )}

          {!selectedAgentId && !selectedRunId && (
            <div style={{ textAlign: 'center', marginTop: '50px' }}>
              <h3 style={{ color: '#94a3b8' }}>Select an item to view details</h3>
            </div>
          )}
        </div>
      </main>
    </div>
  );
}
