export default function StockTable({ stock, warehouses, warehouseId, onWarehouseChange }) {
  return (
    <section className="card">
      <div className="card-header">
        <h2>Stock levels</h2>
        <select
          aria-label="Filter by warehouse"
          value={warehouseId}
          onChange={(event) => onWarehouseChange(event.target.value)}
        >
          <option value="">All warehouses</option>
          {warehouses.map((warehouse) => (
            <option key={warehouse.id} value={warehouse.id}>
              {warehouse.name}
            </option>
          ))}
        </select>
      </div>
      {stock.length === 0 ? (
        <p className="empty">No stock to show</p>
      ) : (
        <div className="table-wrap">
          <table>
            <thead>
              <tr>
                <th>Product</th>
                <th>SKU</th>
                <th>Warehouse</th>
                <th className="number">Quantity</th>
                <th className="number">Reorder level</th>
                <th>Status</th>
              </tr>
            </thead>
            <tbody>
              {stock.map((row) => {
                const low = row.quantity <= row.reorder_level
                return (
                  <tr key={row.id} className={low ? 'low' : ''}>
                    <td>{row.product_name}</td>
                    <td className="muted nowrap">{row.sku}</td>
                    <td>{row.warehouse_name}</td>
                    <td className="number">{row.quantity.toLocaleString()}</td>
                    <td className="number">{row.reorder_level.toLocaleString()}</td>
                    <td>
                      <span className={`badge ${low ? 'red' : ''}`}>{low ? 'Low' : 'OK'}</span>
                    </td>
                  </tr>
                )
              })}
            </tbody>
          </table>
        </div>
      )}
    </section>
  )
}
