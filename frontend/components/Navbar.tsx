'use client'

import Link from 'next/link'
import { FileText } from 'lucide-react'

const navLinks = [
  { href: '/#scoring', label: 'Scoring' },
  { href: '/#how-it-works', label: 'How it works' },
]

export function Navbar() {
  return (
    <header className="fixed top-0 left-0 right-0 z-50 h-16 bg-white/85 backdrop-blur-md border-b border-neutral-200">
      <nav className="container-main h-full flex items-center justify-between" aria-label="Main navigation">
        <Link href="/" className="flex items-center gap-2.5 text-neutral-900 rounded-lg">
          <span className="flex items-center justify-center w-9 h-9 rounded-lg bg-teal-600">
            <FileText className="w-5 h-5 text-white" aria-hidden="true" />
          </span>
          <span className="font-semibold text-lg sm:text-xl tracking-tight text-teal-700">ResumeMatch AI</span>
        </Link>

        <div className="flex items-center gap-8">
          {navLinks.map((link) => (
            <Link
              key={link.href}
              href={link.href}
              className="hidden md:block text-sm font-medium text-neutral-600 hover:text-primary-700 transition-colors"
            >
              {link.label}
            </Link>
          ))}
          <Link href="/dashboard" className="btn-primary text-sm px-4 py-2">
            Analyze resume
          </Link>
        </div>
      </nav>
    </header>
  )
}
