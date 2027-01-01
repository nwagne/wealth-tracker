import { useState } from 'react'

const now = new Date()
const lastMonth = new Date(now.getFullYear(), now.getMonth(), 0)
const iso = (d) =>
  `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`

const EMPTY = {
  month_end: iso(lastMonth), subcategory_id: '', institution: '', instrument: '',
  currency_code: 'CHF', quantity: '', price: '', market_value_chf: '', deposit_chf: '0',
  is_locked: false,
}

export default function EntryForm({ options, entry, onSave, onCancel }) {
  const [form, setForm] = useState(() =>
    entry
      ? Object.fromEntries(Object.keys(EMPTY).map((k) => [k, entry[k] ?? '']))
      : EMPTY)
  const [categoryId, setCategoryId] = useState(() =>
    options.categories.find((c) => c.subcategories.some((s) => s.id === entry?.subcategory_id))?.id
      ?? options.categories[0]?.id)
  const category = options.categories.find((c) => c.id === categoryId)

  const field = (name) => ({
    value: form[name],
    onChange: (e) => setForm({ ...form, [name]: e.target.value }),
  })
  const number = (name) => ({ ...field(name), type: 'number', step: 'any' })

  async function submit(e) {
    e.preventDefault()
    const saved = await onSave({
      ...form,
      quantity: form.quantity === '' ? null : form.quantity,
      price: form.price === '' ? null : form.price,
      deposit_chf: form.deposit_chf || '0',
    })
    // Datum und Kategorie bleiben für die nächste Position stehen
    if (saved) setForm({ ...form, instrument: '', quantity: '', price: '', market_value_chf: '', deposit_chf: '0' })
  }

  return (
    <form onSubmit={submit} className="grid gap-3 sm:grid-cols-3">
      <label>Monatsende<input type="date" required {...field('month_end')} /></label>
      <label>Kategorie
        <select value={categoryId} onChange={(e) => {
          setCategoryId(Number(e.target.value))
          setForm({ ...form, subcategory_id: '', instrument: '' })
        }}>
          {options.categories.map((c) => <option key={c.id} value={c.id}>{c.name}</option>)}
        </select>
      </label>
      <label>Sub-Kategorie
        <select required {...field('subcategory_id')}>
          <option value="">Bitte wählen</option>
          {category?.subcategories.map((s) => <option key={s.id} value={s.id}>{s.name}</option>)}
        </select>
      </label>
      <label>Broker/Bank<input required {...field('institution')} /></label>
      <label>Instrument (ISIN/Valor)
        <input disabled={!category?.requires_instrument} required={category?.requires_instrument} {...field('instrument')} />
      </label>
      <label>Währung
        <select {...field('currency_code')}>
          {options.currencies.map((c) => <option key={c}>{c}</option>)}
        </select>
      </label>
      <label>Anzahl<input {...number('quantity')} min="0" /></label>
      <label>Preis<input {...number('price')} min="0" /></label>
      <label>Marktwert in CHF<input required {...number('market_value_chf')} min="0" /></label>
      <label>Einzahlung im Monat (CHF)<input {...number('deposit_chf')} /></label>
      <label className="!flex-row items-center">
        <input type="checkbox" checked={form.is_locked}
          onChange={(e) => setForm({ ...form, is_locked: e.target.checked })} />
        Gebunden (Vorsorge)
      </label>
      <div className="flex gap-2">
        <button className="rounded bg-slate-900 px-4 py-2 text-white">
          {entry?.id ? 'Änderung speichern' : 'Eintrag speichern'}
        </button>
        {entry && <button type="button" onClick={onCancel}>Abbrechen</button>}
      </div>
    </form>
  )
}
