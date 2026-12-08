const steps = [
  { title: 'Upload your resume', color: 'bg-blue-600', text: 'PDF or DOCX. Skills, experience, education and projects are pulled out automatically.' },
  { title: 'Add the job description', color: 'bg-pink-600', text: 'Paste the text or upload a file. Required and preferred skills are separated.' },
  { title: 'Read the result', color: 'bg-emerald-600', text: 'A score with its breakdown, matched and missing skills, and suggestions.' },
]

export function HowItWorks() {
  return (
    <section id="how-it-works" className="scroll-mt-16 py-20 border-t border-neutral-200">
      <div className="container-main">
        <h2 className="text-heading-xl font-bold text-neutral-900">How it works</h2>
        <ol className="mt-10 grid md:grid-cols-3 gap-8">
          {steps.map((step, i) => (
            <li key={step.title}>
              <span className={`flex items-center justify-center w-10 h-10 rounded-full font-mono font-bold text-white ${step.color}`}>
                {i + 1}
              </span>
              <h3 className="mt-4 font-semibold text-neutral-900">{step.title}</h3>
              <p className="mt-2 text-body-sm text-neutral-600">{step.text}</p>
            </li>
          ))}
        </ol>
      </div>
    </section>
  )
}
