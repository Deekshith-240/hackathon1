import React, { useMemo, useState } from 'react';
import { getTriage } from '../api/healthApi';
import './AiDiagnostic.css';

const parseSymptoms = (value) => (
  value
    .split(/\n|,/)
    .map((symptom) => symptom.trim())
    .filter(Boolean)
);

export default function AiDiagnostic() {
  const [symptomsInput, setSymptomsInput] = useState(
    'Fever\nDry cough\nChest pain\nFatigue'
  );
  const [vitals, setVitals] = useState({
    heart_rate: 110,
    blood_pressure: 145,
    oxygen_levels: 90,
    temperature: 102,
  });
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const symptoms = useMemo(() => parseSymptoms(symptomsInput), [symptomsInput]);

  const handleChange = (key) => (event) => {
    const value = event.target.value;
    setVitals((prev) => ({ ...prev, [key]: value === '' ? '' : Number(value) }));
  };

  const handleSubmit = async (event) => {
    event.preventDefault();
    setError('');
    setResult(null);
    setLoading(true);

    try {
      const payload = {
        symptoms,
        vitals: {
          heart_rate: Number(vitals.heart_rate),
          blood_pressure: Number(vitals.blood_pressure),
          oxygen_levels: Number(vitals.oxygen_levels),
          temperature: Number(vitals.temperature),
        },
      };
      const data = await getTriage(payload);
      setResult(data);
    } catch (err) {
      setError('Failed to run diagnostics. Check backend connection.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="ai-diagnostic-page">
      <div className="ai-diagnostic-container">
        <header className="ai-diagnostic-header">
          <h1>AI Diagnostic Module</h1>
          <p>
            BioBERT converts symptoms into medical features. XGBoost classifies
            the triage level: Emergency, Urgent, or Routine.
          </p>
        </header>

        <form className="ai-diagnostic-form" onSubmit={handleSubmit}>
          <div className="form-card">
            <h2>Patient Symptoms</h2>
            <textarea
              value={symptomsInput}
              onChange={(event) => setSymptomsInput(event.target.value)}
              placeholder="Enter symptoms, one per line"
              rows={6}
            />
            <div className="hint">
              Parsed symptoms: {symptoms.length || 0}
            </div>
          </div>

          <div className="form-card">
            <h2>Vitals</h2>
            <div className="vitals-grid">
              <label>
                Heart Rate (bpm)
                <input
                  type="number"
                  value={vitals.heart_rate}
                  onChange={handleChange('heart_rate')}
                />
              </label>
              <label>
                Blood Pressure (mmHg)
                <input
                  type="number"
                  value={vitals.blood_pressure}
                  onChange={handleChange('blood_pressure')}
                />
              </label>
              <label>
                Oxygen Levels (%)
                <input
                  type="number"
                  value={vitals.oxygen_levels}
                  onChange={handleChange('oxygen_levels')}
                />
              </label>
              <label>
                Temperature (°F)
                <input
                  type="number"
                  value={vitals.temperature}
                  onChange={handleChange('temperature')}
                  step="0.1"
                />
              </label>
            </div>
            <button type="submit" className="run-btn" disabled={loading}>
              {loading ? 'Running...' : 'Run Diagnosis'}
            </button>
          </div>
        </form>

        <div className="result-card">
          <h2>Result</h2>
          {error && <div className="error-text">{error}</div>}
          {!error && !result && (
            <div className="placeholder">Submit inputs to see results.</div>
          )}
          {result && (
            <div className="result-content">
              <div className="result-row">
                <span>Triage</span>
                <strong>{result.triage}</strong>
              </div>
              <div className="result-row">
                <span>Model</span>
                <strong>{result.model || 'BioBERT + XGBoost'}</strong>
              </div>
              <div className="prob-grid">
                {Object.entries(result.probabilities || {}).map(([label, value]) => (
                  <div key={label} className="prob-card">
                    <span>{label}</span>
                    <strong>{value}%</strong>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
