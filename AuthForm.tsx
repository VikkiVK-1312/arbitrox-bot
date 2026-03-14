'use client'

import { FormEvent, useState } from 'react'

export function AuthForm({
  mode,
  onSubmit,
}: {
  mode: 'login' | 'register'
  onSubmit: (payload: { full_name?: string; email: string; password: string }) => Promise<void>
}) {
  const [email, setEmail] = useState('demo@example.com')
  const [password, setPassword] = useState('demo1234')
  const [fullName, setFullName] = useState('Demo User')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  async function handleSubmit(event: FormEvent) {
    event.preventDefault()
    setError('')
    setLoading(true)
    try {
      await onSubmit({ full_name: fullName, email, password })
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Authentication failed')
    } finally {
      setLoading(false)
    }
  }

  return (
    <form onSubmit={handleSubmit} className="space-y-4 rounded-3xl border border-slate-800 bg-slate-900 p-8">
      <h1 className="text-3xl font-bold">{mode === 'login' ? 'Prijava' : 'Registracija'}</h1>
      {mode === 'register' && (
        <input className="w-full rounded-xl border border-slate-700 bg-slate-950 px-4 py-3" placeholder="Puno ime" value={fullName} onChange={(e) => setFullName(e.target.value)} />
      )}
      <input className="w-full rounded-xl border border-slate-700 bg-slate-950 px-4 py-3" placeholder="Email" value={email} onChange={(e) => setEmail(e.target.value)} />
      <input className="w-full rounded-xl border border-slate-700 bg-slate-950 px-4 py-3" placeholder="Lozinka" type="password" value={password} onChange={(e) => setPassword(e.target.value)} />
      {error ? <p className="text-sm text-rose-400">{error}</p> : null}
      <button disabled={loading} className="w-full rounded-xl bg-white px-4 py-3 font-semibold text-slate-950 disabled:opacity-60">
        {loading ? 'Molim pričekaj...' : mode === 'login' ? 'Prijavi se' : 'Kreiraj račun'}
      </button>
    </form>
  )
}
