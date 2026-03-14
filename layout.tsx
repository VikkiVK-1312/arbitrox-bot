import './globals.css'
import type { Metadata } from 'next'

export const metadata: Metadata = {
  title: 'Arbitrox-like MVP',
  description: 'Paper trading dashboard MVP',
}

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  )
}
