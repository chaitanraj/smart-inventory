import { lazy, Suspense, useEffect, useRef, useState } from 'react'
import {
  getAlerts,
  getDaily,
  getMovements,
  getProducts,
  getStock,
  getWarehouses,
} from './api.js'
import { useLiveUpdates } from './useLiveUpdates.js'
import SummaryCards from './components/SummaryCards.jsx'
import StockTable from './components/StockTable.jsx'
import MovementForm from './components/MovementForm.jsx'
import AlertsPanel from './components/AlertsPanel.jsx'
import RecentMovements from './components/RecentMovements.jsx'

const MovementsChart = lazy(() => import('./components/MovementsChart.jsx'))

export default function App() {
  const [stock, setStock] = useState([])
  const [alerts, setAlerts] = useState([])
  const [daily, setDaily] = useState([])
  const [movements, setMovements] = useState([])
  const [products, setProducts] = useState([])
  const [warehouses, setWarehouses] = useState([])
  const [warehouseId, setWarehouseId] = useState('')
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const lastRequest = useRef(0)
  const lastApplied = useRef({})

  async function refresh(key, fetchData, setData) {
    const id = ++lastRequest.current
    const data = await fetchData()
    if (id > (lastApplied.current[key] || 0)) {
      lastApplied.current[key] = id
      setData(data)
    }
  }

  function refreshStock() {
    return Promise.all([
      refresh('stock', () => getStock(), setStock),
      refresh('daily', getDaily, setDaily),
      refresh('movements', getMovements, setMovements),
    ])
  }

  function refreshAlerts() {
    return refresh('alerts', getAlerts, setAlerts)
  }

  function loadAll() {
    return Promise.all([
      refreshStock(),
      refreshAlerts(),
      refresh('products', getProducts, setProducts),
      refresh('warehouses', getWarehouses, setWarehouses),
    ])
      .then(() => {
        setError('')
        setLoading(false)
      })
      .catch((err) => setError(err.message))
  }

  function handleEvent(event) {
    if (event === 'connected') loadAll()
    if (event === 'stock_changed') refreshStock().catch((err) => setError(err.message))
    if (event === 'alerts_changed') refreshAlerts().catch((err) => setError(err.message))
  }

  function retry() {
    setError('')
    loadAll()
  }

  const status = useLiveUpdates(handleEvent)

  useEffect(() => {
    loadAll()
  }, [])

  if (loading && !error) {
    return <div className="loading">Loading inventory…</div>
  }

  const visibleStock = warehouseId
    ? stock.filter((row) => row.warehouse_id === Number(warehouseId))
    : stock

  return (
    <div className="app">
      <header className="header">
        <h1>Smart Inventory</h1>
        <div className="status" role="status">
          <span className={`dot ${status}`} />
          {status === 'live' ? 'Live' : 'Reconnecting'}
        </div>
      </header>

      {error && (
        <div className="banner" role="alert">
          <span>Could not load data: {error}</span>
          <button type="button" onClick={retry}>
            Retry
          </button>
        </div>
      )}

      {!loading && (
        <>
          <SummaryCards products={products} stock={stock} alerts={alerts} />
          <main className="columns">
            <div className="column">
              <StockTable
                stock={visibleStock}
                warehouses={warehouses}
                warehouseId={warehouseId}
                onWarehouseChange={setWarehouseId}
              />
              <Suspense fallback={<section className="card muted">Loading chart…</section>}>
                <MovementsChart daily={daily} />
              </Suspense>
            </div>
            <div className="column">
              <MovementForm products={products} warehouses={warehouses} />
              <AlertsPanel alerts={alerts} />
              <RecentMovements movements={movements} />
            </div>
          </main>
        </>
      )}
    </div>
  )
}
