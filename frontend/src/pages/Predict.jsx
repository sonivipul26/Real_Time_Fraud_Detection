import { useState } from 'react'
import { predictTransaction } from '../api'
import { MdSecurity, MdSend, MdRefresh, MdCasino } from 'react-icons/md'
import Reasons from '../components/Reasons'

const DECISION_VIEW = {
  APPROVE: { icon: '✅', title: 'APPROVED', css: 'genuine' },
  REVIEW: { icon: '👁️', title: 'SENT FOR MANUAL REVIEW', css: 'review' },
  BLOCK: { icon: '🚨', title: 'BLOCKED AS FRAUD', css: 'fraud' },
}

// Feature names in the exact order the API expects
const FEATURE_NAMES = [
  'Time',
  'V1', 'V2', 'V3', 'V4', 'V5', 'V6', 'V7',
  'V8', 'V9', 'V10', 'V11', 'V12', 'V13', 'V14',
  'V15', 'V16', 'V17', 'V18', 'V19', 'V20', 'V21',
  'V22', 'V23', 'V24', 'V25', 'V26', 'V27', 'V28',
  'Amount'
]

// Sample genuine transaction (from dataset)
const SAMPLE_GENUINE = {
  Time: 0, V1: -1.3598, V2: -0.0728, V3: 2.5364, V4: 1.3782,
  V5: -0.3383, V6: 0.4624, V7: 0.2396, V8: 0.0987, V9: 0.3638,
  V10: 0.0908, V11: -0.5516, V12: -0.6178, V13: -0.9914, V14: -0.3112,
  V15: 1.4682, V16: -0.4704, V17: 0.208, V18: 0.0258, V19: 0.404,
  V20: 0.2514, V21: -0.0183, V22: 0.2778, V23: -0.1105, V24: 0.0669,
  V25: 0.1285, V26: -0.1891, V27: 0.1336, V28: -0.0211, Amount: 149.62
}

// Sample suspicious transaction (features that tend to indicate fraud)
const SAMPLE_FRAUD = {
  Time: 406, V1: -2.3122, V2: 1.9519, V3: -1.6085, V4: 3.9979,
  V5: -0.5223, V6: -1.4265, V7: -2.5372, V8: 1.3916, V9: -2.7701,
  V10: -2.7723, V11: 3.2021, V12: -7.2753, V13: 0.8312, V14: -6.4797,
  V15: -0.0754, V16: -9.1694, V17: -5.6587, V18: -2.3702, V19: -1.8155,
  V20: -0.3975, V21: 0.8040, V22: 0.4084, V23: -0.0584, V24: 0.1088,
  V25: 0.1049, V26: 0.0101, V27: 0.2300, V28: 0.2539, Amount: 0.00
}

function Predict() {
  const [formData, setFormData] = useState(
    Object.fromEntries(FEATURE_NAMES.map(f => [f, '']))
  )
  const [result, setResult] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)

  const handleChange = (field, value) => {
    setFormData(prev => ({ ...prev, [field]: value }))
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    setLoading(true)
    setError(null)
    setResult(null)

    try {
      // Convert string inputs to numbers
      const payload = {}
      for (const key of FEATURE_NAMES) {
        const val = parseFloat(formData[key])
        if (isNaN(val)) {
          setError(`Invalid value for ${key}. Please enter a number.`)
          setLoading(false)
          return
        }
        payload[key] = val
      }

      const response = await predictTransaction(payload)
      setResult(response.data)
    } catch (err) {
      if (err.response?.status === 422) {
        setError('Validation error. Please ensure all fields have valid numbers.')
      } else {
        setError('Failed to connect to backend. Is the API running?')
      }
    } finally {
      setLoading(false)
    }
  }

  const loadSample = (sample) => {
    const mapped = {}
    for (const key of FEATURE_NAMES) {
      mapped[key] = String(sample[key] ?? 0)
    }
    setFormData(mapped)
    setResult(null)
    setError(null)
  }

  const clearForm = () => {
    setFormData(Object.fromEntries(FEATURE_NAMES.map(f => [f, ''])))
    setResult(null)
    setError(null)
  }

  const getProbabilityLevel = (prob) => {
    if (prob < 0.3) return 'low'
    if (prob < 0.7) return 'medium'
    return 'high'
  }

  return (
    <div className="page-container fade-in">

      {/* Header */}
      <div className="page-header">
        <h2><MdSecurity style={{ verticalAlign: 'middle', marginRight: 8 }} /> Predict Transaction</h2>
        <p>Enter transaction features to detect potential fraud</p>
      </div>

      {/* Quick Actions */}
      <div style={{ display: 'flex', gap: '12px', marginBottom: '24px', flexWrap: 'wrap' }}>
        <button className="btn btn-secondary btn-sm" onClick={() => loadSample(SAMPLE_GENUINE)}>
          <MdCasino /> Load Genuine Sample
        </button>
        <button className="btn btn-secondary btn-sm" onClick={() => loadSample(SAMPLE_FRAUD)}>
          <MdCasino /> Load Fraud Sample
        </button>
        <button className="btn btn-secondary btn-sm" onClick={clearForm}>
          <MdRefresh /> Clear Form
        </button>
      </div>

      <div className="grid-2">

        {/* Form */}
        <div className="card">
          <div className="card-header">
            <h3 className="card-title">Transaction Features</h3>
          </div>

          <form onSubmit={handleSubmit}>
            <div className="form-grid">
              {FEATURE_NAMES.map((field) => (
                <div className="form-group" key={field}>
                  <label className="form-label">{field}</label>
                  <input
                    type="text"
                    className="form-input"
                    placeholder={`Enter ${field}`}
                    value={formData[field]}
                    onChange={(e) => handleChange(field, e.target.value)}
                    required
                  />
                </div>
              ))}
            </div>

            {error && (
              <div style={{
                padding: '12px 16px',
                background: 'rgba(239,68,68,0.1)',
                border: '1px solid rgba(239,68,68,0.2)',
                borderRadius: '8px',
                color: '#ef4444',
                fontSize: '13px',
                marginTop: '16px',
                marginBottom: '16px'
              }}>
                {error}
              </div>
            )}

            <button
              type="submit"
              className="btn btn-primary"
              style={{ marginTop: '20px', width: '100%' }}
              disabled={loading}
            >
              {loading ? (
                <>
                  <div className="spinner" style={{ width: 18, height: 18, borderWidth: 2 }}></div>
                  Analyzing...
                </>
              ) : (
                <>
                  <MdSend /> Analyze Transaction
                </>
              )}
            </button>
          </form>
        </div>

        {/* Result Panel */}
        <div>
          {result ? (
            <div className={`prediction-result ${(DECISION_VIEW[result.decision] || DECISION_VIEW.APPROVE).css}`}>
              <div className="result-icon">
                {(DECISION_VIEW[result.decision] || DECISION_VIEW.APPROVE).icon}
              </div>
              <div className="result-label">
                {(DECISION_VIEW[result.decision] || DECISION_VIEW.APPROVE).title}
              </div>
              <div className="result-probability">
                Fraud Probability: {(result.fraud_probability * 100).toFixed(4)}%
              </div>

              <div className="probability-bar">
                <div
                  className={`probability-fill ${getProbabilityLevel(result.fraud_probability)}`}
                  style={{ width: `${result.fraud_probability * 100}%` }}
                ></div>
              </div>

              <div style={{
                marginTop: '32px',
                padding: '20px',
                background: 'rgba(255,255,255,0.03)',
                borderRadius: '12px',
                textAlign: 'left'
              }}>
                <h4 style={{ fontSize: '14px', color: '#94a3b8', marginBottom: '12px' }}>
                  Prediction Details
                </h4>
                <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '12px' }}>
                  <div>
                    <div style={{ fontSize: '12px', color: '#64748b' }}>Decision</div>
                    <div style={{ fontSize: '16px', fontWeight: 700 }}>{result.decision}</div>
                  </div>
                  <div>
                    <div style={{ fontSize: '12px', color: '#64748b' }}>Label</div>
                    <div style={{ fontSize: '16px', fontWeight: 700 }}>{result.label}</div>
                  </div>
                  <div>
                    <div style={{ fontSize: '12px', color: '#64748b' }}>Fraud Probability</div>
                    <div style={{ fontSize: '16px', fontWeight: 700 }}>
                      {(result.fraud_probability * 100).toFixed(2)}%
                    </div>
                  </div>
                  <div>
                    <div style={{ fontSize: '12px', color: '#64748b' }}>Model</div>
                    <div style={{ fontSize: '16px', fontWeight: 700 }}>XGBoost</div>
                  </div>
                </div>
              </div>

              <Reasons reasons={result.reasons} />
            </div>
          ) : (
            <div className="card" style={{ height: '100%', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
              <div className="empty-state">
                <div className="empty-icon">🔍</div>
                <h3>No Prediction Yet</h3>
                <p>Fill in the transaction features and click<br />"Analyze Transaction" to see results.</p>
                <p style={{ marginTop: '12px', fontSize: '12px', color: '#64748b' }}>
                  Tip: Use the sample buttons to quickly test
                </p>
              </div>
            </div>
          )}
        </div>

      </div>
    </div>
  )
}

export default Predict
