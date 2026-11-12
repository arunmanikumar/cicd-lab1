import { useEffect, useState } from 'react'

export default function App() {
  const [orders, setOrders] = useState([])
  const [stage, setStage] = useState('')
  const [error, setError] = useState(null)

  useEffect(() => {
    const controller = new AbortController()

    async function load() {
      try {
        const configResponse = await fetch('/config.json', { signal: controller.signal })
        const config = await configResponse.json()
        const response = await fetch(`${config.apiUrl}/orders`, { signal: controller.signal })
        if (!response.ok) throw new Error(`API returned ${response.status}`)
        const data = await response.json()
        setOrders(data.orders)
        setStage(data.stage)
      } catch (err) {
        if (err.name !== 'AbortError') setError(err.message)
      }
    }

    load()
    return () => controller.abort()
  }, [])

  if (error) return <p role="alert">Could not load orders: {error}</p>

  return (
    <main style={{ fontFamily: 'sans-serif', margin: '2rem' }}>
      <h1>Orders ({stage || '...'})</h1>
      <ul>
        {orders.map((o) => (
          <li key={o.order_id}>
            {o.customer}: ${o.total.toFixed(2)} ({o.status})
          </li>
        ))}
      </ul>
    </main>
  )
}
