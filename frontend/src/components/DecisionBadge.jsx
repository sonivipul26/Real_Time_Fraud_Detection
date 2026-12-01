// Shows APPROVE / REVIEW / BLOCK as a colored badge.
// Old rows saved before the decision layer existed have no decision,
// so we fall back to the Fraud / Genuine prediction.

const LABELS = {
  APPROVE: '✓ Approve',
  REVIEW: '👁 Review',
  BLOCK: '⛔ Block',
}

function DecisionBadge({ decision, prediction }) {
  const value = decision || (prediction === 1 ? 'BLOCK' : 'APPROVE')

  return (
    <span className={`badge ${value.toLowerCase()}`}>
      {LABELS[value] || value}
    </span>
  )
}

export default DecisionBadge
