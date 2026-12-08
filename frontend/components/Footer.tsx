export function Footer() {
  return (
    <footer className="border-t border-neutral-200 py-8">
      <div className="container-main flex flex-col sm:flex-row items-center justify-between gap-3 text-body-sm text-neutral-500">
        <p>Built with Next.js, FastAPI and Sentence Transformers</p>
        <a href="https://github.com/abhinav-vollala/ResumeMatch-AI" className="hover:text-primary-700 transition-colors">
          Source code on GitHub
        </a>
      </div>
    </footer>
  )
}
