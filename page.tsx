import Link from 'next/link'

export default function HomePage() {
  return (
    <main className="mx-auto flex min-h-screen max-w-5xl flex-col justify-center px-6">
      <div className="rounded-3xl border border-slate-800 bg-slate-900 p-10">
        <p className="text-sm uppercase tracking-[0.25em] text-slate-400">Paper trading MVP v2</p>
        <h1 className="mt-4 text-5xl font-bold">Arbitrox-like dashboard</h1>
        <p className="mt-4 max-w-2xl text-slate-300">
          Login, bot CRUD, dashboard integracija i Binance-style paper adapter sa EMA/RSI signalima.
        </p>
        <div className="mt-8 flex gap-4">
          <Link href="/login" className="rounded-xl bg-white px-5 py-3 font-medium text-slate-950">
            Login
          </Link>
          <Link href="/register" className="rounded-xl border border-slate-700 px-5 py-3 font-medium">
            Register
          </Link>
        </div>
      </div>
    </main>
  )
}
