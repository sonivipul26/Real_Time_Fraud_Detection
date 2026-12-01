import { useState, useEffect } from 'react'
import { getTransactions } from '../api'
import { MdHistory, MdNavigateBefore, MdNavigateNext } from 'react-icons/md'
import DecisionBadge from '../components/DecisionBadge'

function History() {
  const [data, setData] = useState(null)
  const [page, setPage] = useState(1)
  const [pageSize] = useState(15)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

  useEffect(() => {
    fetchTransactions()
  }, [page])

  const fetchTransactions = async () => {
    try {
      setLoading(true)
      const response = await getTransactions(page, pageSize)
      setData(response.data)
      setError(null)
    } catch (err) {
      setError('Unable to connect to backend. Make sure the API is running on port 8000.')
    } finally {
      setLoading(false)
    }
  }

  if (loading && !data) {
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
          <h2><MdHistory style={{ verticalAlign: 'middle', marginRight: 8 }} /> Transaction History</h2>
          <p>Browse all past predictions</p>
        </div>
        <div className="card">
          <div className="empty-state">
            <div className="empty-icon">⚠️</div>
            <h3>Backend Not Connected</h3>
            <p>{error}</p>
            <button className="btn btn-primary" style={{ marginTop: '16px' }} onClick={fetchTransactions}>
              Retry
            </button>
          </div>
        </div>
      </div>
    )
  }

  return (
    <div className="page-container fade-in">

      {/* Header */}
      <div className="page-header">
        <h2><MdHistory style={{ verticalAlign: 'middle', marginRight: 8 }} /> Transaction History</h2>
        <p>Browse all past predictions — {data?.total || 0} total transactions</p>
      </div>

      {/* Table */}
      <div className="card">
        <div className="card-header">
          <h3 className="card-title">All Transactions</h3>
          <button className="btn btn-secondary btn-sm" onClick={fetchTransactions}>
            Refresh
          </button>
        </div>

        {data?.transactions?.length > 0 ? (
          <>
            <div className="table-container">
              <table>
                <thead>
                  <tr>
                    <th>ID</th>
                    <th>Transaction Time</th>
                    <th>Amount</th>
                    <th>Decision</th>
                    <th>Fraud Probability</th>
                    <th>Source</th>
                    <th>Created At</th>
                  </tr>
                </thead>
                <tbody>
                  {data.transactions.map((t) => (
                    <tr key={t.id}>
                      <td style={{ fontWeight: 600, color: '#f1f5f9' }}>
                        #{t.id}
                      </td>
                      <td>{t.transaction_time.toFixed(2)}s</td>
                      <td style={{ fontWeight: 500 }}>
                        ${t.amount.toFixed(2)}
                      </td>
                      <td>
                        <DecisionBadge decision={t.decision} prediction={t.prediction} />
                      </td>
                      <td>
                        <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                          <div style={{
                            width: '60px',
                            height: '6px',
                            background: 'rgba(255,255,255,0.1)',
                            borderRadius: '3px',
                            overflow: 'hidden'
                          }}>
                            <div style={{
                              width: `${t.fraud_probability * 100}%`,
                              height: '100%',
                              borderRadius: '3px',
                              background: t.fraud_probability > 0.5
                                ? 'linear-gradient(90deg, #f59e0b, #ef4444)'
                                : 'linear-gradient(90deg, #10b981, #34d399)',
                              transition: 'width 0.3s ease'
                            }}></div>
                          </div>
                          <span style={{ fontSize: '13px' }}>
                            {(t.fraud_probability * 100).toFixed(2)}%
                          </span>
                        </div>
                      </td>
                      <td style={{ color: '#94a3b8', fontSize: '13px' }}>
                        {t.source || 'manual'}
                      </td>
                      <td style={{ color: '#64748b', fontSize: '13px' }}>
                        {t.created_at ? new Date(t.created_at).toLocaleString() : '—'}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>

            {/* Pagination */}
            {data.total_pages > 1 && (
              <div className="pagination">
                <button
                  onClick={() => setPage(p => Math.max(1, p - 1))}
                  disabled={page === 1}
                >
                  <MdNavigateBefore />
                </button>

                {Array.from({ length: Math.min(data.total_pages, 7) }, (_, i) => {
                  let pageNum
                  if (data.total_pages <= 7) {
                    pageNum = i + 1
                  } else if (page <= 4) {
                    pageNum = i + 1
                  } else if (page >= data.total_pages - 3) {
                    pageNum = data.total_pages - 6 + i
                  } else {
                    pageNum = page - 3 + i
                  }
                  return (
                    <button
                      key={pageNum}
                      className={page === pageNum ? 'active' : ''}
                      onClick={() => setPage(pageNum)}
                    >
                      {pageNum}
                    </button>
                  )
                })}

                <button
                  onClick={() => setPage(p => Math.min(data.total_pages, p + 1))}
                  disabled={page === data.total_pages}
                >
                  <MdNavigateNext />
                </button>

                <span className="page-info">
                  Page {page} of {data.total_pages}
                </span>
              </div>
            )}
          </>
        ) : (
          <div className="empty-state">
            <div className="empty-icon">📋</div>
            <h3>No Transactions Found</h3>
            <p>Submit a transaction on the Predict page first.</p>
          </div>
        )}
      </div>
    </div>
  )
}

export default History
