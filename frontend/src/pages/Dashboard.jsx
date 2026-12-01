import { useState, useEffect } from 'react'
import {
  getStats,
  getModelInfo,
  startSimulator,
  stopSimulator,
  getSimulatorStatus,
} from '../api'
import DecisionBadge from '../components/DecisionBadge'
import { 
  MdBarChart, 
  MdWarning, 
  MdCheckCircle, 
  MdTrendingUp, 
  MdAttachMoney,
  MdPieChart,
  MdPlayArrow,
  MdStop,
  MdVisibility
} from 'react-icons/md'
import {
  BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer,
  PieChart, Pie, Cell, Legend
} from 'recharts'

function Dashboard() {
  const [stats, setStats] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)
  const [modelInfo, setModelInfo] = useState(null)
  const [sim, setSim] = useState(null)
  const [rate, setRate] = useState(2)
  const [fraudRatio, setFraudRatio] = useState(0.1)

  useEffect(() => {
    fetchStats()
    getModelInfo().then(r => setModelInfo(r.data)).catch(() => {})
    getSimulatorStatus().then(r => setSim(r.data)).catch(() => {})
  }, [])

  // While the simulator runs, refresh stats and counters every 2 seconds.
  useEffect(() => {
    if (!sim?.running) return
    const timer = setInterval(() => {
      fetchStats(true)
      getSimulatorStatus().then(r => setSim(r.data)).catch(() => {})
    }, 2000)
    return () => clearInterval(timer)
  }, [sim?.running])

  const fetchStats = async (silent = false) => {
    try {
      if (!silent) setLoading(true)
      const response = await getStats()
      setStats(response.data)
      setError(null)
    } catch (err) {
      setError('Unable to connect to backend. Make sure the API is running on port 8000.')
    } finally {
      if (!silent) setLoading(false)
    }
  }

  const handleStart = async () => {
    const r = await startSimulator(Number(rate), Number(fraudRatio))
    setSim(r.data)
  }

  const handleStop = async () => {
    const r = await stopSimulator()
    setSim(r.data)
    fetchStats(true)
  }

  if (loading) {
    return (
      <div className="page-container">
        <div className="loading-container">
          <div className="spinner"></div>
        </div>
      </div>
    )
  }

  if (error) {
    return (
      <div className="page-container">
        <div className="page-header">
          <h2>Dashboard</h2>
          <p>Overview of fraud detection activity</p>
        </div>
        <div className="card">
          <div className="empty-state">
            <div className="empty-icon">⚠️</div>
            <h3>Backend Not Connected</h3>
            <p>{error}</p>
            <button className="btn btn-primary" style={{ marginTop: '16px' }} onClick={fetchStats}>
              Retry Connection
            </button>
          </div>
        </div>
      </div>
    )
  }

  const pieData = [
    { name: 'Genuine', value: stats.genuine_count, color: '#10b981' },
    { name: 'Fraud', value: stats.fraud_count, color: '#ef4444' },
  ].filter(d => d.value > 0)

  const barData = stats.recent_transactions?.map((t, i) => ({
    name: `#${t.id}`,
    probability: (t.fraud_probability * 100).toFixed(1),
    amount: t.amount,
  })) || []

  return (
    <div className="page-container fade-in">

      {/* Header */}
      <div className="page-header">
        <h2>Dashboard</h2>
        <p>Overview of fraud detection activity and model performance</p>
      </div>

      {/* Live Simulator */}
      <div className="card" style={{ marginBottom: '24px' }}>
        <div className="card-header">
          <h3 className="card-title">
            <span className={`live-dot ${sim?.running ? 'on' : ''}`}></span>
            Live Transaction Stream {sim?.running ? '(running)' : '(stopped)'}
          </h3>
        </div>

        <p style={{ color: '#94a3b8', fontSize: '13px', marginBottom: '16px' }}>
          Replays real test transactions (never seen during training) through the model,
          one by one, like a payment system would. The true label is known, so we can
          see how many frauds are caught or missed.
        </p>

        <div style={{ display: 'flex', gap: '16px', alignItems: 'flex-end', flexWrap: 'wrap' }}>
          <div className="form-group" style={{ width: 160 }}>
            <label className="form-label">Speed (txn / second)</label>
            <input
              type="number" min="0.5" max="20" step="0.5"
              className="form-input" value={rate}
              disabled={sim?.running}
              onChange={(e) => setRate(e.target.value)}
            />
          </div>

          <div className="form-group" style={{ width: 200 }}>
            <label className="form-label">Fraud share (0 to 1)</label>
            <input
              type="number" min="0" max="1" step="0.05"
              className="form-input" value={fraudRatio}
              disabled={sim?.running}
              onChange={(e) => setFraudRatio(e.target.value)}
            />
          </div>

          {sim?.running ? (
            <button className="btn btn-secondary" onClick={handleStop}>
              <MdStop /> Stop
            </button>
          ) : (
            <button className="btn btn-primary" onClick={handleStart}>
              <MdPlayArrow /> Start Stream
            </button>
          )}
        </div>

        {sim && sim.processed > 0 && (
          <div style={{ display: 'flex', gap: '32px', marginTop: '20px', flexWrap: 'wrap' }}>
            <div>
              <div style={{ fontSize: '12px', color: '#64748b' }}>Processed</div>
              <div style={{ fontSize: '22px', fontWeight: 700 }}>{sim.processed}</div>
            </div>
            <div>
              <div style={{ fontSize: '12px', color: '#64748b' }}>Frauds caught (review or block)</div>
              <div style={{ fontSize: '22px', fontWeight: 700, color: '#10b981' }}>{sim.caught}</div>
            </div>
            <div>
              <div style={{ fontSize: '12px', color: '#64748b' }}>Frauds missed</div>
              <div style={{ fontSize: '22px', fontWeight: 700, color: '#ef4444' }}>{sim.missed}</div>
            </div>
          </div>
        )}

        {sim?.last_error && (
          <p style={{ color: '#ef4444', fontSize: '13px', marginTop: '12px' }}>
            Error: {sim.last_error}
          </p>
        )}
      </div>

      {/* Decision Cards */}
      <div className="stats-grid">

        <div className="stat-card success">
          <div className="stat-icon"><MdCheckCircle /></div>
          <div className="stat-value">{(stats.approve_count ?? 0).toLocaleString()}</div>
          <div className="stat-label">Approved</div>
        </div>

        <div className="stat-card warning">
          <div className="stat-icon"><MdVisibility /></div>
          <div className="stat-value">{(stats.review_count ?? 0).toLocaleString()}</div>
          <div className="stat-label">Sent for Review</div>
        </div>

        <div className="stat-card danger">
          <div className="stat-icon"><MdWarning /></div>
          <div className="stat-value">{(stats.block_count ?? 0).toLocaleString()}</div>
          <div className="stat-label">Blocked</div>
        </div>

      </div>

      {/* Model thresholds */}
      {modelInfo?.at_review_threshold?.threshold !== undefined && (
        <div className="card" style={{ marginBottom: '24px' }}>
          <div className="card-header">
            <h3 className="card-title">How decisions are made</h3>
          </div>
          <p style={{ color: '#94a3b8', fontSize: '13px', lineHeight: 1.7 }}>
            Probability below <b>{modelInfo.review_threshold}</b> is approved.
            From <b>{modelInfo.review_threshold}</b> up to <b>{modelInfo.block_threshold}</b> goes
            to a human analyst. At <b>{modelInfo.block_threshold}</b> or above it is blocked.
            <br />
            The review cutoff is the one with the lowest business cost
            (missed fraud costs {modelInfo.assumptions?.cost_missed_fraud}, a false alarm
            costs {modelInfo.assumptions?.cost_false_alarm}). On the test set it catches{' '}
            <b>{(modelInfo.at_review_threshold.recall * 100).toFixed(0)}%</b> of frauds, compared
            with <b>{(modelInfo.at_default_threshold.recall * 100).toFixed(0)}%</b> at the default
            0.5 cutoff. The block cutoff keeps precision at{' '}
            <b>{(modelInfo.at_block_threshold.precision * 100).toFixed(0)}%</b>.
          </p>
        </div>
      )}

      {/* Stats Cards */}
      <div className="stats-grid">

        <div className="stat-card primary">
          <div className="stat-icon"><MdBarChart /></div>
          <div className="stat-value">{stats.total_transactions.toLocaleString()}</div>
          <div className="stat-label">Total Transactions</div>
        </div>

        <div className="stat-card danger">
          <div className="stat-icon"><MdWarning /></div>
          <div className="stat-value">{stats.fraud_count.toLocaleString()}</div>
          <div className="stat-label">Fraud Detected</div>
        </div>

        <div className="stat-card success">
          <div className="stat-icon"><MdCheckCircle /></div>
          <div className="stat-value">{stats.genuine_count.toLocaleString()}</div>
          <div className="stat-label">Genuine Transactions</div>
        </div>

        <div className="stat-card info">
          <div className="stat-icon"><MdTrendingUp /></div>
          <div className="stat-value">{stats.fraud_rate}%</div>
          <div className="stat-label">Fraud Rate</div>
        </div>

        <div className="stat-card cyan">
          <div className="stat-icon"><MdAttachMoney /></div>
          <div className="stat-value">${stats.avg_transaction_amount.toFixed(2)}</div>
          <div className="stat-label">Avg Transaction Amount</div>
        </div>

        <div className="stat-card danger">
          <div className="stat-icon"><MdAttachMoney /></div>
          <div className="stat-value">${stats.avg_fraud_amount.toFixed(2)}</div>
          <div className="stat-label">Avg Fraud Amount</div>
        </div>

      </div>

      {/* Charts Row */}
      <div className="grid-2" style={{ marginBottom: '32px' }}>

        {/* Pie Chart */}
        <div className="card fade-in-up">
          <div className="card-header">
            <h3 className="card-title"><MdPieChart style={{ marginRight: 8, verticalAlign: 'middle' }} /> Transaction Distribution</h3>
          </div>
          {pieData.length > 0 ? (
            <div className="chart-container">
              <ResponsiveContainer width="100%" height={280}>
                <PieChart>
                  <Pie
                    data={pieData}
                    cx="50%"
                    cy="50%"
                    innerRadius={60}
                    outerRadius={100}
                    paddingAngle={5}
                    dataKey="value"
                    animationDuration={800}
                  >
                    {pieData.map((entry, index) => (
                      <Cell key={index} fill={entry.color} />
                    ))}
                  </Pie>
                  <Tooltip
                    contentStyle={{
                      background: '#1f2937',
                      border: '1px solid rgba(148,163,184,0.1)',
                      borderRadius: '8px',
                      color: '#f1f5f9'
                    }}
                  />
                  <Legend
                    wrapperStyle={{ color: '#94a3b8', fontSize: '13px' }}
                  />
                </PieChart>
              </ResponsiveContainer>
            </div>
          ) : (
            <div className="empty-state">
              <p>No transaction data yet</p>
            </div>
          )}
        </div>

        {/* Bar Chart - Recent Fraud Probability */}
        <div className="card fade-in-up">
          <div className="card-header">
            <h3 className="card-title"><MdBarChart style={{ marginRight: 8, verticalAlign: 'middle' }} /> Recent Fraud Probability (%)</h3>
          </div>
          {barData.length > 0 ? (
            <div className="chart-container">
              <ResponsiveContainer width="100%" height={280}>
                <BarChart data={barData}>
                  <CartesianGrid strokeDasharray="3 3" stroke="rgba(148,163,184,0.1)" />
                  <XAxis dataKey="name" tick={{ fill: '#94a3b8', fontSize: 12 }} />
                  <YAxis tick={{ fill: '#94a3b8', fontSize: 12 }} domain={[0, 100]} />
                  <Tooltip
                    contentStyle={{
                      background: '#1f2937',
                      border: '1px solid rgba(148,163,184,0.1)',
                      borderRadius: '8px',
                      color: '#f1f5f9'
                    }}
                    formatter={(value) => [`${value}%`, 'Fraud Probability']}
                  />
                  <Bar
                    dataKey="probability"
                    fill="#6366f1"
                    radius={[4, 4, 0, 0]}
                    animationDuration={800}
                  />
                </BarChart>
              </ResponsiveContainer>
            </div>
          ) : (
            <div className="empty-state">
              <p>No transaction data yet</p>
            </div>
          )}
        </div>

      </div>

      {/* Recent Transactions Table */}
      <div className="card fade-in-up">
        <div className="card-header">
          <h3 className="card-title">Recent Transactions</h3>
          <button className="btn btn-secondary btn-sm" onClick={fetchStats}>
            Refresh
          </button>
        </div>

        {stats.recent_transactions?.length > 0 ? (
          <div className="table-container">
            <table>
              <thead>
                <tr>
                  <th>ID</th>
                  <th>Amount</th>
                  <th>Decision</th>
                  <th>Fraud Probability</th>
                  <th>Time</th>
                </tr>
              </thead>
              <tbody>
                {stats.recent_transactions.map((t) => (
                  <tr key={t.id}>
                    <td style={{ fontWeight: 600, color: '#f1f5f9' }}>#{t.id}</td>
                    <td>${t.amount.toFixed(2)}</td>
                    <td>
                      <DecisionBadge decision={t.decision} prediction={t.prediction} />
                    </td>
                    <td>{(t.fraud_probability * 100).toFixed(2)}%</td>
                    <td style={{ color: '#64748b' }}>
                      {t.created_at ? new Date(t.created_at).toLocaleString() : '—'}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : (
          <div className="empty-state">
            <div className="empty-icon">📊</div>
            <h3>No Transactions Yet</h3>
            <p>Submit a transaction on the Predict page to see data here.</p>
          </div>
        )}
      </div>

    </div>
  )
}

export default Dashboard
