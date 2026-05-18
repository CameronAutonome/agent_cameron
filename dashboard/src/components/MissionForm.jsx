import React, { useState } from 'react';
import { api } from '../api';

export function MissionForm({ onMissionCreated, onError }) {
  const [prompt, setPrompt] = useState("");
  const [constraints, setConstraints] = useState("");
  const [submitting, setSubmitting] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!prompt.trim()) return;

    setSubmitting(true);
    try {
      const data = await api.createMission({
        workflow: "orchestrator",
        inputs: { prompt: prompt.trim(), constraints: constraints.trim() }
      });
      setPrompt("");
      setConstraints("");
      onMissionCreated(data);
    } catch (err) {
      onError(`Failed to create task: ${err.message}`);
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="mission-form">
      <h3>New Task</h3>
      <form onSubmit={handleSubmit} style={{ display: 'flex', flexDirection: 'column', gap: '10px' }}>
        <div>
          <label>Task:</label>
          <textarea
            value={prompt}
            onChange={(e) => setPrompt(e.target.value)}
            placeholder="Describe what you want the system to do..."
            style={{ minHeight: '80px' }}
          />
        </div>
        <div>
          <label>Constraints:</label>
          <textarea
            value={constraints}
            onChange={(e) => setConstraints(e.target.value)}
            placeholder="Optional constraints or requirements..."
            style={{ minHeight: '60px' }}
          />
        </div>

        <button
          type="submit"
          disabled={submitting || !prompt.trim()}
        >
          {submitting ? 'Creating...' : 'Create Task'}
        </button>
      </form>
    </div>
  );
}
