import { useEffect, useState } from 'react'
import { CartesianGrid, Legend, Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import { api } from './api.js'
import EntryForm from './EntryForm.jsx'

const chf = (v) => Number(v).toLocaleString('de-CH', { style: 'currency', currency: 'CHF' })

export default function Entry() {
  const [options, setOptions] = useState(null)
  const [entries, setEntries] = useState([])
  const [history, setHistory] = useState([])
  const [editing, setEditing] = useState(null)
  const [error, setError] = useState('')
  const [filter, setFilter] = useState('')
  const [target, setTarget] = useState('')

  async function load() {
    const [o, e, h] = await Promise.all([api('/options'), api('/entries'), api('/net-worth')])
    setOptions(o)
    setEntries(e)
    setHistory(h.map((r) => ({ ...r, total: Number(r.total), frei: Number(r.frei), vorsorge: Number(r.vorsorge) })))
  }

  useEffect(() => { load().catch((e) => setError(e.message)) }, [])

  async function run(action) {
    try {
      setError('')
      await action()
      await load()
      return true
    } catch (e) {
      setError(e.message)
      return false
    }
  }

  // Vorlage ohne id: wird beim Speichern als neuer Eintrag angelegt
  const duplicate = (e) => {
    const now = new Date()
    const end = new Date(now.getFullYear(), now.getMonth(), 0)
    const lastEnd = `${end.getFullYear()}-${String(end.getMonth() + 1).padStart(2, '0')}-${end.getDate()}`
    const newest = months[0] > lastEnd ? months[0] : lastEnd
    setEditing({ ...e, id: undefined, copyOf: e.id, month_end: newest, deposit_chf: 0 })
    window.scrollTo({ top: 0, behavior: 'smooth' })
  }

  const save = (data) => run(async () => {
    await api(editing?.id ? `/entries/${editing.id}` : '/entries', editing?.id ? 'PUT' : 'POST', data)
    setEditing(null)
  })

  const subName = (id) =>
    options.categories.flatMap((c) => c.subcategories).find((s) => s.id === id)?.name
  const latest = history.at(-1)
  const months = [...new Set(entries.map((e) => e.month_end))]
  const shown = months.includes(filter) ? filter : months[0]

  const copy = () => run(async () => {
    await api(`/entries/copy?source=${shown}&target=${target}-01`, 'POST')
    const [y, m] = target.split('-').map(Number)
    setFilter(`${target}-${new Date(y, m, 0).getDate()}`)
    setTarget('')
  })

  return (
    <main className="mx-auto max-w-5xl space-y-8 p-4">
      <h1 className="text-2xl font-semibold">
        {latest ? `Reinvermögen ${chf(latest.total)}` : 'Wealth Tracker'}
      </h1>
      {error && <p role="alert" className="text-red-700">{error}</p>}

      <div className="h-72">
        <ResponsiveContainer>
          <LineChart data={history}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey="month_end" />
            <YAxis width={80} />
            <Tooltip formatter={chf} />
            <Legend />
            <Line dataKey="total" name="Total" stroke="#0f172a" strokeWidth={2} />
            <Line dataKey="frei" name="Freies Vermögen" stroke="#0f766e" />
            <Line dataKey="vorsorge" name="Vorsorge" stroke="#b45309" />
          </LineChart>
        </ResponsiveContainer>
      </div>

      {options && (
        <EntryForm key={editing?.id ?? `new-${editing?.copyOf ?? ''}`} options={options} entry={editing}
          onSave={save} onCancel={() => setEditing(null)} />
      )}

      <div className="flex flex-wrap items-end gap-3">
        <label>Angezeigter Monat
          <select value={shown ?? ''} onChange={(e) => setFilter(e.target.value)}>
            {months.map((m) => <option key={m}>{m}</option>)}
          </select>
        </label>
        <label>Kopieren nach<input type="month" value={target} onChange={(e) => setTarget(e.target.value)} /></label>
        <button disabled={!target} onClick={copy} className="rounded bg-slate-900 px-4 py-2 text-white disabled:opacity-40">
          Monat kopieren
        </button>
      </div>

      <div className="overflow-x-auto">
        <table className="w-full text-sm">
          <thead>
            <tr><th>Monat</th><th>Sub-Kategorie</th><th>Broker/Bank</th><th>Instrument</th><th>Marktwert</th><th></th></tr>
          </thead>
          <tbody>
            {options && entries.filter((e) => e.month_end === shown).map((e) => (
              <tr key={e.id}>
                <td>{e.month_end}</td><td>{subName(e.subcategory_id)}</td>
                <td>{e.institution}</td><td>{e.instrument}</td><td>{chf(e.market_value_chf)}</td>
                <td className="space-x-3">
                  <button onClick={() => { setEditing(e); window.scrollTo({ top: 0, behavior: 'smooth' }) }}>Bearbeiten</button>
                  <button onClick={() => duplicate(e)}>Kopieren</button>
                  <button onClick={() => window.confirm('Eintrag löschen?') && run(() => api(`/entries/${e.id}`, 'DELETE'))}>Löschen</button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </main>
  )
}
