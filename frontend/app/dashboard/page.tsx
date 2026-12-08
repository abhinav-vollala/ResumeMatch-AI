import { Metadata } from 'next'
import { Navbar } from '../../components/Navbar'
import { DashboardClient } from './DashboardClient'

export const metadata: Metadata = {
  title: 'Dashboard',
  description: 'Your ResumeMatch AI dashboard - analyze resumes against job descriptions',
}

export default function DashboardPage() {
  return (
    <>
      <Navbar />
      <DashboardClient />
    </>
  )
}
