import { useState } from 'react'
import { createMovement } from '../api.js'

export default function MovementForm({ products, warehouses }) {
  const [productId, setProductId] = useState('')
  const [warehouseId, setWarehouseId] = useState('')
  const [type, setType] = useState('IN')
  const [quantity, setQuantity] = useState('')
  const [submitting, setSubmitting] = useState(false)
  const [error, setError] = useState('')
  const [success, setSuccess] = useState('')

  async function handleSubmit(event) {
    event.preventDefault()
    setSubmitting(true)
    setError('')
    setSuccess('')
    try {
      const movement = await createMovement({
        product_id: Number(productId),
        warehouse_id: Number(warehouseId),
        movement_type: type,
        quantity: Number(quantity),
      })
      setSuccess(`Movement recorded. New quantity: ${movement.new_quantity.toLocaleString()}`)
      setQuantity('')
    } catch (err) {
      setError(err.message)
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <section className="card">
      <div className="card-header">
        <h2>Record movement</h2>
      </div>
      <form onSubmit={handleSubmit}>
        <fieldset disabled={submitting}>
          <label>
            Product
            <select required value={productId} onChange={(event) => setProductId(event.target.value)}>
              <option value="">Select a product</option>
              {products.map((product) => (
                <option key={product.id} value={product.id}>
                  {product.name}
                </option>
              ))}
            </select>
          </label>
          <label>
            Warehouse
            <select
              required
              value={warehouseId}
              onChange={(event) => setWarehouseId(event.target.value)}
            >
              <option value="">Select a warehouse</option>
              {warehouses.map((warehouse) => (
                <option key={warehouse.id} value={warehouse.id}>
                  {warehouse.name}
                </option>
              ))}
            </select>
          </label>
          <div className="toggle" role="group" aria-label="Movement type">
            {['IN', 'OUT'].map((option) => (
              <button
                key={option}
                type="button"
                aria-pressed={type === option}
                onClick={() => setType(option)}
              >
                {option}
              </button>
            ))}
          </div>
          <label>
            Quantity
            <input
              type="number"
              min="1"
              step="1"
              required
              value={quantity}
              onChange={(event) => setQuantity(event.target.value)}
            />
          </label>
          <button type="submit" className="primary">
            {submitting ? 'Saving…' : 'Record movement'}
          </button>
        </fieldset>
        {error && (
          <p className="form-message" role="alert">
            {error}
          </p>
        )}
        {success && (
          <p className="form-message muted" role="status">
            {success}
          </p>
        )}
      </form>
    </section>
  )
}
