import React, { useState, useEffect } from 'react';
import { api } from '../api';

const formatDate = (dateString) => {
  if (!dateString) return "";
  const d = new Date(dateString);
  if (isNaN(d.getTime())) return dateString;
  return d.toISOString().replace('T', ' ').substring(0, 19);
};

export function RunDetails({ runId, onError }) {
  const [runDetail, setRunDetail] = useState(null);
  const [selectedArtifact, setSelectedArtifact] = useState(null);
  const [loading, setLoading] = useState(false);
  const [approving, setApproving] = useState(false);

  useEffect(() => {
    setSelectedArtifact(null);
    if (!runId) {
      setRunDetail(null);
      return;
    }

    const fetchRun = async () => {
      setLoading(true);
      try {
        const data = await api.getRun(runId);
        setRunDetail(data);
      } catch (err) {
        onError(`Failed to load run details: ${err.message}`);
      } finally {
        setLoading(false);
      }
    };

    fetchRun();
    const interval = setInterval(fetchRun, 4000);
    return () => clearInterval(interval);
  }, [runId]);

  const loadArtifact = async (name) => {
    if (selectedArtifact?.name === name) {
      setSelectedArtifact(null);
      return;
    }
    try {
      const content = await api.getArtifact(runId, name);
      setSelectedArtifact({ name, content });
    } catch (err) {
      onError(`Failed to load artifact: ${err.message}`);
    }
  };

  const handleApprove = async () => {
    setApproving(true);
    try {
      await api.approveRun(runId);
      // Details will refresh via the interval
    } catch (err) {
      onError(`Approval failed: ${err.message}`);
    } finally {
      setApproving(false);
    }
  };

  if (!runId) return null;
  if (loading && !runDetail) return <div>Loading run details...</div>;
  if (!runDetail) return null;

  return (
    <div className="run-details">
      <h2>Run Details</h2>
      <div className="info-card">
        <div className="info-row"><strong>Status:</strong> {runDetail.status}</div>
        <div className="info-row"><strong>Workflow:</strong> {runDetail.workflow}</div>
        {runDetail.updated_at && <div className="info-row"><strong>Updated:</strong> {formatDate(runDetail.updated_at)}</div>}
      </div>

      {runDetail.status === 'pending_approval' && (
        <div className="hotl-panel">
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
            <div>
              <h3>🖐️ Human-on-the-loop Approval Required</h3>
              <p style={{ fontSize: '13px', margin: '4px 0', opacity: 0.8 }}>
                <strong>Reason:</strong> {runDetail.blackboard?.approval_reason || "Checkpoint reached"}
              </p>
            </div>
            <button 
              className="approve-btn" 
              onClick={handleApprove}
              disabled={approving}
            >
              {approving ? "Approving..." : "Approve & Resume →"}
            </button>
          </div>
        </div>
      )}

      {runDetail.error && (
        <div className="alert alert-error" style={{ marginBottom: '15px' }}>
          <strong>Error:</strong> {runDetail.error}
        </div>
      )}

      <h3>Artifacts</h3>
      <div style={{ display: 'flex', gap: '8px', flexWrap: 'wrap', marginBottom: '15px' }}>
        {runDetail.artifacts && Object.entries(runDetail.artifacts).length > 0 ? 
          Object.entries(runDetail.artifacts).map(([name, path]) => (
            <button
              key={name}
              onClick={() => loadArtifact(name)}
              className={`artifact-btn ${selectedArtifact?.name === name ? 'active' : ''}`}
            >
              {selectedArtifact?.name === name ? 'Hide' : name}
            </button>
          )) : <div style={{ fontSize: '11px', opacity: 0.5 }}>No artifacts generated yet</div>
        }
      </div>

      {selectedArtifact && (
        <div style={{ marginBottom: '20px' }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '10px' }}>
            <h4>{selectedArtifact.name}</h4>
            <a href={`${api.baseUrl}/api/runs/${runId}/artifacts/${selectedArtifact.name}`} target="_blank" rel="noreferrer" style={{ color: '#22d3ee', fontSize: '12px' }}>Open Raw →</a>
          </div>
          <pre style={{ maxHeight: '400px' }}>
            {selectedArtifact.content}
          </pre>
        </div>
      )}

      <h3>Logs</h3>
      <pre style={{ maxHeight: '300px' }}>
        {runDetail.log || "(waiting for logs...)"}
      </pre>
    </div>
  );
}
