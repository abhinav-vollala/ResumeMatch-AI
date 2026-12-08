const parts = [
  { weight: 35, name: 'Skill match', card: 'border-blue-200 bg-blue-50', number: 'text-blue-600', text: 'Required and preferred skills, with synonyms normalised and "A or B" choices handled.' },
  { weight: 25, name: 'Semantic similarity', card: 'border-pink-200 bg-pink-50', number: 'text-pink-600', text: 'Sentence-transformer embeddings (all-MiniLM-L6-v2) compare meaning, not just words.' },
  { weight: 20, name: 'TF-IDF similarity', card: 'border-amber-200 bg-amber-50', number: 'text-amber-600', text: 'Classic word-level overlap between the resume and the job description.' },
  { weight: 10, name: 'Experience', card: 'border-emerald-200 bg-emerald-50', number: 'text-emerald-600', text: 'Years of experience compared with what the job asks for.' },
  { weight: 5, name: 'Education', card: 'border-violet-200 bg-violet-50', number: 'text-violet-600', text: 'Degree level compared with the stated requirement.' },
  { weight: 5, name: 'Keywords', card: 'border-cyan-200 bg-cyan-50', number: 'text-cyan-600', text: 'How many of the job\u2019s key terms appear in the resume.' },
]

export function Scoring() {
  return (
    <section id="scoring" className="scroll-mt-16 py-20 border-t border-neutral-200">
      <div className="container-main">
        <h2 className="text-heading-xl font-bold text-neutral-900">How the score works</h2>
        <p className="mt-3 text-neutral-600">Six signals, fixed weights, no black box.</p>
        <div className="mt-10 grid sm:grid-cols-2 lg:grid-cols-3 gap-5">
          {parts.map((part) => (
            <div key={part.name} className={`rounded-xl border p-6 transition-transform hover:-translate-y-1 ${part.card}`}>
              <p className={`text-3xl font-extrabold ${part.number}`}>{part.weight}%</p>
              <h3 className="mt-3 font-semibold text-neutral-900">{part.name}</h3>
              <p className="mt-2 text-body-sm text-neutral-600">{part.text}</p>
            </div>
          ))}
        </div>
      </div>
    </section>
  )
}
