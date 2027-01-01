import { Bar, CartesianGrid, Cell, ComposedChart, Legend, Line, Pie, PieChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'

const chf = (v) => Number(v).toLocaleString('de-CH', { style: 'currency', currency: 'CHF', maximumFractionDigits: 0 })
const pct = (v) => (v == null ? '–' : `${v.toFixed(1)} %`)
const COLORS = ['#2563eb', '#dc2626', '#d97706', '#15803d', '#7c3aed', '#0891b2', '#db2777', '#65a30d', '#475569', '#92400e', '#94a3b8']
const sum = (rows) => rows.reduce((a, r) => a + r.value, 0)

function Chart({ data, format = chf, children }) {
  return (
    <div className="h-72">
      <ResponsiveContainer>
        <ComposedChart data={data}>
          <CartesianGrid strokeDasharray="3 3" />
          <XAxis dataKey="month" />
          <YAxis width={90} tickFormatter={format} />
          <Tooltip formatter={format} />
          <Legend />
          {children}
        </ComposedChart>
      </ResponsiveContainer>
    </div>
  )
}

function Donut({ title, data }) {
  const total = sum(data)
  return (
    <section>
      <h2 className="font-semibold">{title}</h2>
      <div className="h-56">
        <ResponsiveContainer>
          <PieChart>
            <Pie data={data} dataKey="value" nameKey="name" innerRadius={50} outerRadius={90}>
              {data.map((d, i) => <Cell key={d.name} fill={COLORS[i % COLORS.length]} />)}
            </Pie>
            <Tooltip formatter={chf} />
          </PieChart>
        </ResponsiveContainer>
      </div>
      <ul className="text-sm">
        {data.map((d, i) => (
          <li key={d.name} className="flex justify-between">
            <span><span style={{ color: COLORS[i % COLORS.length] }}>● </span>{d.name}</span>
            <span>{pct((d.value / total) * 100)}</span>
          </li>
        ))}
      </ul>
    </section>
  )
}

// Monatsende als YYYY-MM-DD (month: 1-12, 0 = Dezember des Vorjahres)
const monthEnd = (year, month) => new Date(Date.UTC(year, month, 0)).toISOString().slice(0, 10)

const PERIODS = [
  ['Letzter Monat', (y, m) => monthEnd(y, m - 1)],
  ['Year to date', (y) => monthEnd(y, 0)],
  ['Letzte 12 Monate', (y, m) => monthEnd(y - 1, m)],
]

// Reinvermögen ohne Pensionskasse
const withoutPension = (h) => h.total - sum(h.balance.filter((b) => b.name.startsWith('Pensionskasse')))

function change(history, end, base) {
  const [y, m] = end.split('-').map(Number)
  const now = history.find((h) => h.month === end)
  const before = history.find((h) => h.month === base(y, m))
  if (!now || !before) return null
  const total = withoutPension(now) - withoutPension(before)
  const gain = now.inv_gain - before.inv_gain
  return { total, gain, saved: total - gain }
}

function Savings({ history, month }) {
  const [y, m] = month.split('-').map(Number)
  const previous = monthEnd(y, m - 1)
  const show = (v) => (v == null ? '–' : chf(v))
  return (
    <div className="overflow-x-auto">
      <table className="w-full text-sm">
        <caption className="text-left font-semibold">Veränderung per {month} (ohne Pensionskasse)</caption>
        <thead><tr><th></th>{PERIODS.map(([label]) => <th key={label}>{label}</th>)}</tr></thead>
        <tbody>
          {[['total', 'Vermögenszu-/abnahme'], ['gain', 'Rendite aus Anlagen'], ['saved', 'Sparrate']].map(([key, label]) => (
            <tr key={key}>
              <th>{label}</th>
              {PERIODS.map(([name, base]) => (
                <td key={name}>
                  {show(change(history, month, base)?.[key])}
                  <div className="text-xs text-slate-500">Stand Vormonat: {show(change(history, previous, base)?.[key])}</div>
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}

export function Wealth({ data, month }) {
  const groups = (names) => names.map((g) => {
    const rows = month.balance.filter((b) => b.group === g)
    return (
      <tbody key={g}>
        <tr><th>{g}</th><th>{chf(sum(rows))}</th></tr>
        {rows.map((r) => <tr key={r.name}><td>{r.name}</td><td>{chf(r.value)}</td></tr>)}
      </tbody>
    )
  })
  return (
    <>
      <div className="grid items-start gap-6 sm:grid-cols-2">
        <table className="text-sm"><caption className="text-left font-semibold">Aktiva</caption>{groups(['Vorsorge', 'Freies Vermögen'])}</table>
        <table className="text-sm"><caption className="text-left font-semibold">Passiva</caption>{groups(['Passiva'])}
          <tbody><tr><th>Reinvermögen</th><th>{chf(month.total)}</th></tr></tbody>
        </table>
      </div>
      <Savings history={data.history} month={month.month} />
      <Chart data={data.history}>
        <Bar stackId="a" dataKey="vorsorge" name="Vorsorge" fill="#2563eb" />
        <Bar stackId="a" dataKey="frei" name="Freies Vermögen" fill="#dc2626" />
        <Line dataKey="total" name="Reinvermögen" stroke="#d97706" strokeWidth={2} />
      </Chart>
    </>
  )
}

export function Allocation({ data, month }) {
  return (
    <>
      <Donut title="Asset Allocation (ohne Pensionskasse)" data={month.allocation} />
      <h2 className="font-semibold">Anlagevermögen vs. Einzahlungen</h2>
      <Chart data={data.history}>
        <Bar dataKey="inv_paid" name="Einzahlungen" fill="#2563eb" />
        <Line dataKey="inv_value" name="Anlagevermögen" stroke="#dc2626" />
      </Chart>
      <h2 className="font-semibold">Rendite absolut und annualisiert</h2>
      <Chart data={data.history} format={pct}>
        <Line dataKey="inv_return_pct" name="Total" stroke="#2563eb" />
        <Line dataKey="inv_annual_pct" name="Annualisiert" stroke="#dc2626" />
      </Chart>
    </>
  )
}

const NAMES = { '58848705': 'Swisscanto Avant 95', '125615212': 'FTSE All-World', '24209517': 'MSCI EM IMI', BTC: 'Bitcoin' }

export function Breakdown({ data }) {
  const total = sum(data.positions)
  const old = Object.entries(data.as_of).filter(([, d]) => Date.now() - new Date(d) > 100 * 864e5)
  const latest = data.history.at(-1)
  const row = (name, p) => (
    <tr key={name}>
      <td>{name}</td><td>{pct((p.value / total) * 100)}</td><td>{chf(p.value)}</td><td>{chf(p.paid)}</td>
      <td>{chf(p.gain)}</td><td>{pct(p.return_pct)}</td><td>{pct(p.annual_pct)}</td>
    </tr>
  )
  return (
    <>
      <p className="text-sm">Stand {latest.month}</p>
      {old.length > 0 && <p role="alert" className="text-red-700">Fondsdaten veraltet: {old.map(([i]) => NAMES[i] ?? i).join(', ')}</p>}
      <div className="overflow-x-auto">
        <table className="w-full text-sm">
          <thead><tr>{['Anlage', 'Anteil', 'Wert', 'Einzahlungen', 'Rendite CHF', 'Rendite', 'p.a.'].map((h) => <th key={h}>{h}</th>)}</tr></thead>
          <tbody>
            {data.positions.map((p) => row(NAMES[p.instrument] ?? p.instrument, p))}
            {row('Total', { value: latest.inv_value, paid: latest.inv_paid, gain: latest.inv_gain, return_pct: latest.inv_return_pct, annual_pct: latest.inv_annual_pct })}
          </tbody>
        </table>
      </div>
      <div className="grid gap-8 sm:grid-cols-2">
        <Donut title="Regionen" data={data.breakdown.region} />
        <Donut title="Länder" data={data.breakdown.country} />
        <Donut title="Grösste Firmen" data={data.breakdown.company} />
        <Donut title="Sektoren" data={data.breakdown.sector} />
      </div>
    </>
  )
}
