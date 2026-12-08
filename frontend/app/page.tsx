import { Footer } from '../components/Footer'
import { Hero } from '../components/Hero'
import { HowItWorks } from '../components/HowItWorks'
import { Navbar } from '../components/Navbar'
import { Scoring } from '../components/Scoring'

export default function Home() {
  return (
    <>
      <Navbar />
      <main>
        <Hero />
        <Scoring />
        <HowItWorks />
      </main>
      <Footer />
    </>
  )
}
