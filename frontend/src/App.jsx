import { useEffect, useState } from 'react'
import { api } from './api.js'
import { Allocation, Breakdown, Wealth } from './Dashboard.jsx'
import Entry from './Entry.jsx'

const PAGES = { Vermögen: Wealth, 'Asset Allocation': Allocation, 'Investment Breakdown': Breakdown, Eingabe: null }

export default function App() {
  const [page, setPage] = useState('Vermögen')
  const [data, setData] = useState(null)
  const [selected, setSelected] = useState('')
  const [error, setError] = useState('')
  const Page = PAGES[page]

  // bei App-Start und bei jedem Seitenwechsel neu laden
  useEffect(() => {
    api('/analytics').then(setData).catch((e) => setError(e.message))
  }, [page])

  const month = data?.history.find((m) => m.month === selected) ?? data?.history.at(-1)

  return (
    <div>
      <nav className="flex flex-wrap items-center gap-4 border-b p-3">
        {Object.keys(PAGES).map((p) => (
          <button key={p} onClick={() => setPage(p)} className={p === page ? 'font-semibold underline' : ''}>{p}</button>
        ))}
        {month && Page && Page !== Breakdown && (
          <select value={month.month} onChange={(e) => setSelected(e.target.value)}>
            {data.history.map((m) => <option key={m.month}>{m.month}</option>)}
          </select>
        )}
      </nav>
      {error && <p role="alert" className="p-4 text-red-700">{error}</p>}
      {!Page ? <Entry /> : (
        <main className="mx-auto max-w-5xl space-y-6 p-4">
          {month ? <Page data={data} month={month} /> : <p>Noch keine Daten.</p>}
        </main>
      )}
    </div>
  )
}
