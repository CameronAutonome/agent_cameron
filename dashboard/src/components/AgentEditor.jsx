import React from 'react';

export function AgentEditor({ agentId, agentContent, setAgentContent, agentMeta, saving, onSave }) {
  if (!agentId) return null;

  return (
    <div className="agent-editor">
      <h2>Agent Details</h2>
      <div className="info-card">
        <div className="info-row"><strong>ID:</strong> {agentId}</div>
        <div className="info-row"><strong>Model:</strong> {agentMeta?.model || "-"}</div>
        <div className="info-row"><strong>Description:</strong> {agentMeta?.description || "-"}</div>
      </div>

      <div style={{ marginBottom: '15px' }}>
        <h3>Agent Instructions</h3>
        <textarea
          value={agentContent}
          onChange={(e) => setAgentContent(e.target.value)}
          rows={15}
        />
      </div>

      <button 
        onClick={onSave} 
        disabled={saving || !agentId}
      >
        {saving ? "Saving..." : "Save Agent Instructions"}
      </button>
    </div>
  );
}
