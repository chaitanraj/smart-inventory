export default function SummaryCards({ products, stock, alerts }) {
  const openAlerts = alerts.filter((alert) => alert.status === 'OPEN')
  const cards = [
    { label: 'Total products', value: products.length },
    { label: 'Units in stock', value: stock.reduce((sum, row) => sum + row.quantity, 0) },
    {
      label: 'Low-stock alerts',
      value: openAlerts.filter((alert) => alert.alert_type === 'LOW_STOCK').length,
      tone: 'red',
    },
    {
      label: 'Fast-depleting alerts',
      value: openAlerts.filter((alert) => alert.alert_type === 'FAST_DEPLETING').length,
      tone: 'amber',
    },
  ]

  return (
    <section className="summary">
      {cards.map((card) => (
        <div className="card" key={card.label}>
          <div className="muted">{card.label}</div>
          <div className={`summary-value ${card.value > 0 && card.tone ? card.tone : ''}`}>
            {card.value.toLocaleString()}
          </div>
        </div>
      ))}
    </section>
  )
}
