'use client'

import { FormEvent, useState } from 'react'
import { Bot, RiskSettings } from '@/lib/api'

const strategyOptions = [
  { value: 'ema_crossover', label: 'EMA Crossover' },
  { value: 'rsi_bb', label: 'RSI + Bollinger Bands' },
]

export function BotManager({
  bots,
  onCreate,
  onRun,
  onToggle,
  onDelete,
  onSaveRisk,
}: {
  bots: Bot[]
  onCreate: (payload: { name: string; strategy: string; symbol: string; timeframe: string }) => Promise<void>
  onRun: (botId: number) => Promise<void>
  onToggle: (botId: number) => Promise<void>
  onDelete: (botId: number) => Promise<void>
  onSaveRisk: (botId: number, payload: RiskSettings) => Promise<void>
}) {
  const [form, setForm] = useState({ name: '', strategy: 'ema_crossover', symbol: 'BTCUSDT', timeframe: '15m' })
  const [workingBotId, setWorkingBotId] = useState<number | null>(null)

  async function handleCreate(e: FormEvent) {
    e.preventDefault()
    await onCreate(form)
    setForm({ name: '', strategy: 'ema_crossover', symbol: 'BTCUSDT', timeframe: '15m' })
  }

  return (
    <div className="space-y-6">
      <form onSubmit={handleCreate} className="grid gap-3 rounded-2xl border border-slate-800 bg-slate-900 p-5 md:grid-cols-4">
        <input className="rounded-xl border border-slate-700 bg-slate-950 px-4 py-3" placeholder="Ime bota" value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} />
        <input className="rounded-xl border border-slate-700 bg-slate-950 px-4 py-3" placeholder="Symbol" value={form.symbol} onChange={(e) => setForm({ ...form, symbol: e.target.value.toUpperCase() })} />
        <select className="rounded-xl border border-slate-700 bg-slate-950 px-4 py-3" value={form.strategy} onChange={(e) => setForm({ ...form, strategy: e.target.value })}>
          {strategyOptions.map((item) => <option key={item.value} value={item.value}>{item.label}</option>)}
        </select>
        <div className="flex gap-3">
          <select className="w-full rounded-xl border border-slate-700 bg-slate-950 px-4 py-3" value={form.timeframe} onChange={(e) => setForm({ ...form, timeframe: e.target.value })}>
            {['5m', '15m', '1h', '4h'].map((timeframe) => <option key={timeframe} value={timeframe}>{timeframe}</option>)}
          </select>
          <button className="rounded-xl bg-white px-4 py-3 font-medium text-slate-950">Dodaj</button>
        </div>
      </form>

      <div className="space-y-4">
        {bots.map((bot) => (
          <div key={bot.id} className="rounded-2xl border border-slate-800 bg-slate-900 p-5">
            <div className="flex flex-col gap-4 md:flex-row md:items-center md:justify-between">
              <div>
                <h3 className="text-xl font-semibold">{bot.name}</h3>
                <p className="text-sm text-slate-400">{bot.symbol} · {bot.strategy} · {bot.timeframe} · {bot.paper_exchange}</p>
                <p className="mt-2 text-sm text-slate-300">Zadnji signal: <span className="font-medium text-white">{bot.last_signal}</span></p>
                <p className="text-sm text-slate-300">Paper balance: ${bot.paper_balance.toFixed(2)}</p>
              </div>
              <div className="flex flex-wrap gap-2">
                <button onClick={async () => { setWorkingBotId(bot.id); await onRun(bot.id); setWorkingBotId(null) }} className="rounded-xl border border-slate-700 px-4 py-2">{workingBotId === bot.id ? 'Radi...' : 'Run once'}</button>
                <button onClick={() => onToggle(bot.id)} className="rounded-xl border border-slate-700 px-4 py-2">{bot.is_active ? 'Pauziraj' : 'Aktiviraj'}</button>
                <button onClick={() => onDelete(bot.id)} className="rounded-xl border border-rose-900 px-4 py-2 text-rose-300">Obriši</button>
              </div>
            </div>

            <div className="mt-4 grid gap-3 md:grid-cols-5">
              <RiskField label="Risk %" defaultValue={bot.risk_settings.risk_per_trade_pct} onSave={(value) => onSaveRisk(bot.id, { ...bot.risk_settings, risk_per_trade_pct: value })} />
              <RiskField label="SL %" defaultValue={bot.risk_settings.stop_loss_pct} onSave={(value) => onSaveRisk(bot.id, { ...bot.risk_settings, stop_loss_pct: value })} />
              <RiskField label="TP %" defaultValue={bot.risk_settings.take_profit_pct} onSave={(value) => onSaveRisk(bot.id, { ...bot.risk_settings, take_profit_pct: value })} />
              <RiskField label="Max day loss %" defaultValue={bot.risk_settings.max_daily_loss_pct} onSave={(value) => onSaveRisk(bot.id, { ...bot.risk_settings, max_daily_loss_pct: value })} />
              <RiskField label="Max positions" defaultValue={bot.risk_settings.max_open_positions} onSave={(value) => onSaveRisk(bot.id, { ...bot.risk_settings, max_open_positions: Math.round(value) })} />
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}

function RiskField({ label, defaultValue, onSave }: { label: string; defaultValue: number; onSave: (value: number) => Promise<void> }) {
  const [value, setValue] = useState(String(defaultValue))
  return (
    <label className="block">
      <span className="mb-2 block text-xs uppercase tracking-wide text-slate-400">{label}</span>
      <div className="flex gap-2">
        <input className="w-full rounded-xl border border-slate-700 bg-slate-950 px-3 py-2" value={value} onChange={(e) => setValue(e.target.value)} />
        <button onClick={() => onSave(Number(value))} className="rounded-xl border border-slate-700 px-3 py-2 text-sm">Save</button>
      </div>
    </label>
  )
}
