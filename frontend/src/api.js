export const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'
export const WS_URL = API_URL.replace(/^http/, 'ws') + '/ws'

async function request(path, options) {
  const response = await fetch(API_URL + path, options)
  if (!response.ok) {
    const body = await response.json().catch(() => ({}))
    const detail = Array.isArray(body.detail) ? body.detail[0]?.msg : body.detail
    throw new Error(detail || `Request failed (${response.status})`)
  }
  return response.json()
}

export function getStock(warehouseId) {
  return request(warehouseId ? `/stock?warehouse_id=${warehouseId}` : '/stock')
}

export function getAlerts() {
  return request('/alerts')
}

export function getDaily() {
  return request('/movements/daily?days=30')
}

export function getMovements() {
  return request('/movements?limit=10')
}

export function getProducts() {
  return request('/products')
}

export function getWarehouses() {
  return request('/warehouses')
}

export function createMovement(body) {
  return request('/movements', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body),
  })
}
