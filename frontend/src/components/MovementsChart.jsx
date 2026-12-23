import {
  Bar,
  BarChart,
  CartesianGrid,
  Legend,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'

const DAY_MS = 24 * 60 * 60 * 1000

function lastThirtyDays(daily) {
  const totals = new Map(daily.map((row) => [row.date, row]))
  const now = Date.now()
  return Array.from({ length: 30 }, (_, index) => {
    const date = new Date(now - (29 - index) * DAY_MS).toISOString().slice(0, 10)
    return totals.get(date) || { date, total_in: 0, total_out: 0 }
  })
}

function formatDay(date) {
  return new Date(`${date}T00:00:00`).toLocaleDateString(undefined, {
    month: 'short',
    day: 'numeric',
  })
}

export default function MovementsChart({ daily }) {
  return (
    <section className="card">
      <div className="card-header">
        <h2>Movements, last 30 days</h2>
      </div>
      <ResponsiveContainer width="100%" height={280}>
        <BarChart data={lastThirtyDays(daily)} barGap={2} margin={{ top: 8, right: 0, bottom: 0, left: 0 }}>
          <CartesianGrid vertical={false} stroke="var(--grid)" />
          <XAxis
            dataKey="date"
            tickFormatter={formatDay}
            tick={{ fill: 'var(--muted)', fontSize: 12 }}
            stroke="var(--grid)"
            tickLine={false}
            minTickGap={24}
          />
          <YAxis
            allowDecimals={false}
            tickFormatter={(value) => value.toLocaleString()}
            tick={{ fill: 'var(--muted)', fontSize: 12 }}
            axisLine={false}
            tickLine={false}
            width={48}
          />
          <Tooltip
            isAnimationActive={false}
            labelFormatter={formatDay}
            formatter={(value) => value.toLocaleString()}
            cursor={{ fill: 'var(--hover)' }}
            contentStyle={{
              background: 'var(--card)',
              border: '1px solid var(--border)',
              borderRadius: 6,
            }}
            itemStyle={{ color: 'var(--text)' }}
          />
          <Legend formatter={(value) => <span className="legend-label">{value}</span>} />
          <Bar
            dataKey="total_in"
            name="Total in"
            fill="var(--series-in)"
            radius={[4, 4, 0, 0]}
            isAnimationActive={false}
          />
          <Bar
            dataKey="total_out"
            name="Total out"
            fill="var(--series-out)"
            radius={[4, 4, 0, 0]}
            isAnimationActive={false}
          />
        </BarChart>
      </ResponsiveContainer>
    </section>
  )
}
