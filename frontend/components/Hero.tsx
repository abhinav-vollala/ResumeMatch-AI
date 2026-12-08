'use client'

import { motion } from 'framer-motion'
import Link from 'next/link'
import { ArrowRight } from 'lucide-react'

const example = [
  { label: 'Skill match', value: 87, color: 'bg-blue-500' },
  { label: 'Semantic similarity', value: 72, color: 'bg-pink-500' },
  { label: 'Keyword coverage', value: 75, color: 'bg-cyan-500' },
  { label: 'Experience', value: 100, color: 'bg-emerald-500' },
]

export function Hero() {
  return (
    <section className="relative overflow-hidden pt-32 pb-20 lg:pt-44 lg:pb-28">
      <div className="absolute -top-40 right-0 w-[34rem] h-[34rem] rounded-full bg-pink-300/25 blur-3xl" aria-hidden="true" />
      <div className="absolute -bottom-40 -left-20 w-[30rem] h-[30rem] rounded-full bg-blue-300/25 blur-3xl" aria-hidden="true" />
      <div className="absolute top-24 left-1/3 w-72 h-72 rounded-full bg-amber-200/30 blur-3xl" aria-hidden="true" />
      <div className="container-main relative grid lg:grid-cols-2 gap-14 items-center">
        <motion.div initial={{ opacity: 0, y: 24 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.6 }}>
          <h1 className="text-display-sm sm:text-display-md font-extrabold tracking-tight text-neutral-900">
            See how well your resume <span className="gradient-text">fits the job</span>
          </h1>
          <p className="mt-6 text-body-lg text-neutral-600 max-w-xl">
            Upload a resume and paste a job description. You get a score, the skills you match and miss,
            and the reasons behind every point.
          </p>
          <div className="mt-8 flex flex-wrap gap-4">
            <Link href="/dashboard" className="btn-primary group px-6">
              Analyze my resume
              <ArrowRight className="w-4 h-4 transition-transform group-hover:translate-x-1" aria-hidden="true" />
            </Link>
            <Link href="/#scoring" className="btn-outline px-6">How the score works</Link>
          </div>
        </motion.div>

        <motion.div
          className="rounded-2xl border border-neutral-200 bg-white p-6 sm:p-8 shadow-2xl"
          initial={{ opacity: 0, y: 24 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 0.15 }}
        >
          <div className="flex items-end justify-between">
            <div>
              <p className="text-caption uppercase tracking-widest text-neutral-500">Example result</p>
              <p className="mt-1 font-semibold text-neutral-900">Full Stack Developer</p>
            </div>
            <p className="text-5xl font-extrabold gradient-text">
              70<span className="text-lg text-neutral-500">/100</span>
            </p>
          </div>
          <div className="mt-8 space-y-5">
            {example.map((item, i) => (
              <div key={item.label}>
                <div className="flex justify-between text-body-sm">
                  <span className="text-neutral-700">{item.label}</span>
                  <span className="font-mono text-neutral-600">{item.value}%</span>
                </div>
                <div className="mt-2 h-2 rounded-full bg-neutral-100 overflow-hidden">
                  <motion.div
                    className={`h-full rounded-full ${item.color}`}
                    initial={{ width: 0 }}
                    animate={{ width: `${item.value}%` }}
                    transition={{ duration: 0.9, delay: 0.4 + i * 0.1 }}
                  />
                </div>
              </div>
            ))}
          </div>
        </motion.div>
      </div>
    </section>
  )
}
