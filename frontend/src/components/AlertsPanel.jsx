const TYPES = {
  LOW_STOCK: { label: 'Low stock', tone: 'red' },
  FAST_DEPLETING: { label: 'Fast depleting', tone: 'amber' },
}

function formatTime(value) {
  return new Date(value).toLocaleString(undefined, { dateStyle: 'medium', timeStyle: 'short' })
}

export default function AlertsPanel({ alerts }) {
  const newestFirst = [...alerts].sort((a, b) => new Date(b.created_at) - new Date(a.created_at))
  const open = newestFirst.filter((alert) => alert.status === 'OPEN')
  const resolved = newestFirst.filter((alert) => alert.status !== 'OPEN')

  return (
    <section className="card">
      <div className="card-header">
        <h2>Alerts</h2>
      </div>
      {open.length === 0 && <p className="empty">No open alerts</p>}
      <ul className="alerts">
        {[...open, ...resolved].map((alert) => {
          const isOpen = alert.status === 'OPEN'
          const { label, tone } = TYPES[alert.alert_type]
          return (
            <li key={alert.id} className={isOpen ? '' : 'muted'}>
              <div className="alert-meta">
                <span className={`badge ${isOpen ? tone : ''}`}>{label}</span>
                <span className="muted">
                  {isOpen ? '' : 'Resolved · '}
                  {formatTime(isOpen ? alert.created_at : alert.resolved_at)}
                </span>
              </div>
              <div>{alert.message}</div>
            </li>
          )
        })}
      </ul>
    </section>
  )
}
