import { render, screen } from '@testing-library/react'
import { vi, test, expect } from 'vitest'
import App from './App.jsx'

test('renders orders returned by the API', async () => {
  globalThis.fetch = vi
    .fn()
    .mockResolvedValueOnce({ ok: true, json: async () => ({ apiUrl: 'http://api.test' }) })
    .mockResolvedValueOnce({
      ok: true,
      json: async () => ({
        stage: 'dev',
        orders: [{ order_id: 1, customer: 'Acme Corp', total: 10, status: 'PAID' }],
      }),
    })

  render(<App />)

  expect(await screen.findByText(/Acme Corp/)).toBeTruthy()
})
