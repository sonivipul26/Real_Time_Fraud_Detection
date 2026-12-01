// Shows the top SHAP reasons for one prediction as horizontal bars.
// Orange/red bars push the score towards fraud, green bars push it away.

function Reasons({ reasons }) {
  if (!reasons || reasons.length === 0) return null

  const maxImpact = Math.max(...reasons.map(r => Math.abs(r.impact)), 0.0001)

  return (
    <div style={{
      marginTop: '24px',
      padding: '20px',
      background: 'rgba(255,255,255,0.03)',
      borderRadius: '12px',
      textAlign: 'left'
    }}>
      <h4 style={{ fontSize: '14px', color: '#94a3b8', marginBottom: '4px' }}>
        Why this score? (SHAP)
      </h4>
      <p style={{ fontSize: '12px', color: '#64748b', marginBottom: '16px' }}>
        Features that moved the fraud score the most.
      </p>

      {reasons.map((r) => {
        const up = r.impact > 0
        return (
          <div className="reason-row" key={r.feature}>
            <div className="reason-name">{r.feature}</div>
            <div className="reason-bar-track">
              <div
                className={`reason-bar ${up ? 'up' : 'down'}`}
                style={{ width: `${(Math.abs(r.impact) / maxImpact) * 100}%` }}
              ></div>
            </div>
            <div className="reason-meta">
              value {r.value} · {up ? '↑ fraud' : '↓ fraud'}
            </div>
          </div>
        )
      })}
    </div>
  )
}

export default Reasons
