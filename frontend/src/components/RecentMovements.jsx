function formatTime(value) {
  return new Date(value).toLocaleString(undefined, {
    month: 'short',
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
  })
}

export default function RecentMovements({ movements }) {
  return (
    <section className="card">
      <div className="card-header">
        <h2>Recent movements</h2>
      </div>
      {movements.length === 0 ? (
        <p className="empty">No movements yet</p>
      ) : (
        <div className="table-wrap">
          <table>
            <thead>
              <tr>
                <th>Time</th>
                <th>Product</th>
                <th>Warehouse</th>
                <th>Type</th>
                <th className="number">Quantity</th>
              </tr>
            </thead>
            <tbody>
              {movements.slice(0, 10).map((movement) => (
                <tr key={movement.id}>
                  <td className="muted">{formatTime(movement.created_at)}</td>
                  <td>{movement.product_name}</td>
                  <td>{movement.warehouse_name}</td>
                  <td>{movement.movement_type}</td>
                  <td className="number">{movement.quantity.toLocaleString()}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </section>
  )
}
