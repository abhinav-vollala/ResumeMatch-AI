'use client'

import { useState, useRef, useCallback, useEffect } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import {
  FileText,
  Upload,
  Check,
  AlertCircle,
  Loader2,
  Sparkles,
  Target,
  Search,
  Lightbulb,
  File,
  ArrowRight,
  ChevronDown,
  Trash2,
  Briefcase,
  GraduationCap,
  FolderGit2,
  Award,
  Globe,
  Github,
  Linkedin,
  Mail,
  Phone,
  MapPin,
  Clock,
  Layers,
  CheckCircle2,
  XCircle,
  BarChart3,
  TrendingUp,
  AlertTriangle,
  HelpCircle,
  RotateCcw,
} from 'lucide-react'
import Link from 'next/link'
import {
  analyzeResume,
  analyzeJobDescription,
  analyzeMatch,
  ResumeProfileResponse,
  JobProfileResponse,
  MatchResultResponse,
} from '@/app/lib/api'

/* ------------------------------------------------------------------ */
/*  Types                                                              */
/* ------------------------------------------------------------------ */

interface FileInfo {
  file: File
  name: string
  size: number
  type: string
}

type UploadState = 'idle' | 'selected' | 'uploading' | 'success' | 'error'

/* ------------------------------------------------------------------ */
/*  Helpers                                                            */
/* ------------------------------------------------------------------ */

const ALLOWED_EXTENSIONS = ['.pdf', '.docx']
const MAX_FILE_SIZE = 10 * 1024 * 1024 // 10 MB
const MAX_JD_CHARS = 10000

function formatFileSize(bytes: number): string {
  if (bytes < 1024) return `${bytes} B`
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`
  return `${(bytes / (1024 * 1024)).toFixed(2)} MB`
}

function getFileExtension(name: string): string {
  const dot = name.lastIndexOf('.')
  return dot >= 0 ? name.slice(dot).toLowerCase() : ''
}

function validateFile(file: File): string | null {
  const ext = getFileExtension(file.name)
  if (!ALLOWED_EXTENSIONS.includes(ext)) {
    return `Unsupported file type "${ext}". Only PDF and DOCX files are allowed.`
  }
  if (file.size === 0) {
    return 'File is empty.'
  }
  if (file.size > MAX_FILE_SIZE) {
    return `File is too large (${formatFileSize(file.size)}). Maximum size is 10 MB.`
  }
  return null
}

function getScoreColor(score: number): { text: string; bg: string; border: string; ring: string } {
  if (score >= 85) return { text: 'text-emerald-500', bg: 'bg-emerald-500/10', border: 'border-emerald-500/30', ring: '#10b981' }
  if (score >= 70) return { text: 'text-primary-500', bg: 'bg-primary-500/10', border: 'border-primary-500/30', ring: '#6366f1' }
  if (score >= 50) return { text: 'text-amber-500', bg: 'bg-amber-500/10', border: 'border-amber-500/30', ring: '#f59e0b' }
  if (score >= 35) return { text: 'text-orange-500', bg: 'bg-orange-500/10', border: 'border-orange-500/30', ring: '#f97316' }
  return { text: 'text-red-500', bg: 'bg-red-500/10', border: 'border-red-500/30', ring: '#ef4444' }
}

/* ------------------------------------------------------------------ */
/*  Component                                                          */
/* ------------------------------------------------------------------ */

const EXAMPLE_JD = `Full Stack Developer
Required Skills: Python, React, REST APIs, PostgreSQL, Git
Preferred: Docker, AWS, Kubernetes
Responsibilities: Build web applications and APIs. Work with the frontend team.
Qualifications: Bachelor's degree in Computer Science.`

export function DashboardClient() {
  // --- Resume state ---
  const [resumeFile, setResumeFile] = useState<FileInfo | null>(null)
  const [resumeState, setResumeState] = useState<UploadState>('idle')
  const [resumeProfile, setResumeProfile] = useState<ResumeProfileResponse | null>(null)
  const [resumeError, setResumeError] = useState<string | null>(null)
  const [resumeDragOver, setResumeDragOver] = useState(false)
  const [resumeShowRaw, setResumeShowRaw] = useState(false)
  const [resumeActiveTab, setResumeActiveTab] = useState<'skills' | 'experience' | 'education' | 'projects'>('skills')
  const resumeInputRef = useRef<HTMLInputElement>(null)

  // --- JD state ---
  const [jdText, setJdText] = useState('')
  const [jdFile, setJdFile] = useState<FileInfo | null>(null)
  const [jdState, setJdState] = useState<UploadState>('idle')
  const [jdProfile, setJdProfile] = useState<JobProfileResponse | null>(null)
  const [jdError, setJdError] = useState<string | null>(null)
  const [jdMode, setJdMode] = useState<'text' | 'file'>('text')
  const [jdShowRaw, setJdShowRaw] = useState(false)
  const jdInputRef = useRef<HTMLInputElement>(null)

  // --- Match state ---
  const [isMatching, setIsMatching] = useState(false)
  const [matchResult, setMatchResult] = useState<MatchResultResponse | null>(null)
  const [matchError, setMatchError] = useState<string | null>(null)
  const [expandedEvidenceSkill, setExpandedEvidenceSkill] = useState<string | null>(null)
  const matchSectionRef = useRef<HTMLDivElement>(null)

  // --- Derived ---
  const resumeReady = resumeState === 'success' && resumeProfile !== null
  const jdReady = jdState === 'success' && jdProfile !== null
  const canAnalyze = resumeReady && jdReady && !isMatching

  /* ---------------------------------------------------------------- */
  /*  Resume handlers                                                  */
  /* ---------------------------------------------------------------- */

  const handleResumeFile = useCallback((file: File) => {
    const error = validateFile(file)
    if (error) {
      setResumeError(error)
      setResumeState('error')
      return
    }
    setResumeFile({
      file,
      name: file.name,
      size: file.size,
      type: getFileExtension(file.name).replace('.', '').toUpperCase(),
    })
    setResumeError(null)
    setResumeState('selected')
    setResumeProfile(null)
    setMatchResult(null)
  }, [])

  const handleResumeDrop = useCallback(
    (e: React.DragEvent) => {
      e.preventDefault()
      setResumeDragOver(false)
      const file = e.dataTransfer.files[0]
      if (file) handleResumeFile(file)
    },
    [handleResumeFile],
  )

  const handleResumePick = useCallback(
    (e: React.ChangeEvent<HTMLInputElement>) => {
      const file = e.target.files?.[0]
      if (file) handleResumeFile(file)
      e.target.value = ''
    },
    [handleResumeFile],
  )

  const resetResume = useCallback(() => {
    setResumeFile(null)
    setResumeState('idle')
    setResumeProfile(null)
    setResumeError(null)
    setResumeShowRaw(false)
    setMatchResult(null)
  }, [])

  const uploadResume = useCallback(async () => {
    if (!resumeFile) return
    setResumeState('uploading')
    setResumeError(null)
    try {
      const result = await analyzeResume(resumeFile.file)
      setResumeProfile(result)
      setResumeState('success')
    } catch (err: any) {
      setResumeError(err.message || 'Failed to extract and analyze resume.')
      setResumeState('error')
    }
  }, [resumeFile])

  useEffect(() => {
    if (resumeState === 'selected' && resumeFile) {
      uploadResume()
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [resumeState])

  /* ---------------------------------------------------------------- */
  /*  JD handlers                                                      */
  /* ---------------------------------------------------------------- */

  const handleJdFile = useCallback((file: File) => {
    const error = validateFile(file)
    if (error) {
      setJdError(error)
      setJdState('error')
      return
    }
    setJdFile({
      file,
      name: file.name,
      size: file.size,
      type: getFileExtension(file.name).replace('.', '').toUpperCase(),
    })
    setJdError(null)
    setJdState('selected')
    setJdProfile(null)
    setMatchResult(null)
  }, [])

  const handleJdPick = useCallback(
    (e: React.ChangeEvent<HTMLInputElement>) => {
      const file = e.target.files?.[0]
      if (file) handleJdFile(file)
      e.target.value = ''
    },
    [handleJdFile],
  )

  const resetJd = useCallback(() => {
    setJdText('')
    setJdFile(null)
    setJdState('idle')
    setJdProfile(null)
    setJdError(null)
    setJdShowRaw(false)
    setMatchResult(null)
  }, [])

  const uploadJd = useCallback(async () => {
    setJdState('uploading')
    setJdError(null)
    try {
      if (jdMode === 'text') {
        const result = await analyzeJobDescription(jdText)
        setJdProfile(result)
      } else if (jdFile) {
        const result = await analyzeJobDescription(undefined, jdFile.file)
        setJdProfile(result)
      }
      setJdState('success')
    } catch (err: any) {
      setJdError(err.message || 'Failed to process job description.')
      setJdState('error')
    }
  }, [jdMode, jdText, jdFile])

  useEffect(() => {
    if (jdState === 'selected' && jdFile && jdMode === 'file') {
      uploadJd()
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [jdState])

  const submitJdText = useCallback(() => {
    if (jdText.trim().length === 0) return
    uploadJd()
  }, [jdText, uploadJd])

  /* ---------------------------------------------------------------- */
  /*  Match Action                                                     */
  /* ---------------------------------------------------------------- */

  const handleRunMatch = useCallback(async () => {
    if (!resumeFile) return
    setIsMatching(true)
    setMatchError(null)
    try {
      const result = await analyzeMatch(
        resumeFile.file,
        jdMode === 'text' ? jdText : undefined,
        jdMode === 'file' && jdFile ? jdFile.file : undefined
      )
      setMatchResult(result)
      setTimeout(() => {
        matchSectionRef.current?.scrollIntoView({ behavior: 'smooth', block: 'start' })
      }, 100)
    } catch (err: any) {
      setMatchError(err.message || 'Failed to compute compatibility match.')
    } finally {
      setIsMatching(false)
    }
  }, [resumeFile, jdMode, jdText, jdFile])

  /* ---------------------------------------------------------------- */
  /*  Render                                                           */
  /* ---------------------------------------------------------------- */

  return (
    <div className="min-h-screen bg-neutral-50 dark:bg-neutral-900 pt-16">
      <div className="container-main py-12 lg:py-20">
        <motion.div
          className="max-w-5xl mx-auto"
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, ease: 'easeOut' }}
        >
          {/* Header */}
          <div className="text-center mb-12">
            <h1 className="text-display-sm lg:text-display-md font-bold text-neutral-950 dark:text-neutral-50 tracking-tight mb-4 text-balance">
              Resume–Job Match
              <br />
              <span className="gradient-text">Analyzer</span>
            </h1>
            <p className="text-body-lg text-neutral-600 dark:text-neutral-400 text-balance max-w-2xl mx-auto">
              Upload your resume, add a job description, and see your score with the reasons behind it.
            </p>
          </div>

          <div className="space-y-8">
            {/* ============================================ */}
            {/*  RESUME SECTION                               */}
            {/* ============================================ */}
            <section className="card-elevated p-6 lg:p-8" aria-labelledby="resume-heading">
              <div className="flex items-center justify-between mb-6">
                <div className="flex items-center gap-3">
                  <div className="w-10 h-10 rounded-xl bg-blue-100 flex items-center justify-center">
                    <Upload className="w-5 h-5 text-blue-600" aria-hidden="true" />
                  </div>
                  <div>
                    <h2 id="resume-heading" className="text-heading-sm font-bold text-neutral-950 dark:text-neutral-50">
                      Resume
                    </h2>
                    <p className="text-body-sm text-neutral-500 dark:text-neutral-400">PDF or DOCX, max 10 MB</p>
                  </div>
                </div>
                {resumeState !== 'idle' && (
                  <button
                    type="button"
                    onClick={resetResume}
                    className="btn-ghost text-body-sm text-neutral-500 hover:text-red-500 dark:hover:text-red-400 gap-1.5 px-3 py-1.5"
                    aria-label="Remove resume"
                  >
                    <Trash2 className="w-4 h-4" aria-hidden="true" />
                    Remove
                  </button>
                )}
              </div>

              <AnimatePresence mode="wait">
                {/* IDLE */}
                {resumeState === 'idle' && (
                  <motion.div
                    key="resume-idle"
                    initial={{ opacity: 0 }}
                    animate={{ opacity: 1 }}
                    exit={{ opacity: 0 }}
                    transition={{ duration: 0.2 }}
                  >
                    <div
                      role="button"
                      tabIndex={0}
                      aria-label="Drop resume file here or click to browse"
                      className={`relative flex flex-col items-center justify-center gap-3 p-10 rounded-xl border-2 border-dashed transition-all cursor-pointer
                        ${
                          resumeDragOver
                            ? 'border-primary-500 bg-primary-50/50 dark:bg-primary-900/20 scale-[1.01]'
                            : 'border-neutral-300 dark:border-neutral-700 hover:border-primary-400 dark:hover:border-primary-500 hover:bg-neutral-50 dark:hover:bg-neutral-800/50'
                        }`}
                      onDragOver={(e) => {
                        e.preventDefault()
                        setResumeDragOver(true)
                      }}
                      onDragLeave={() => setResumeDragOver(false)}
                      onDrop={handleResumeDrop}
                      onClick={() => resumeInputRef.current?.click()}
                      onKeyDown={(e) => {
                        if (e.key === 'Enter' || e.key === ' ') {
                          e.preventDefault()
                          resumeInputRef.current?.click()
                        }
                      }}
                    >
                      <Upload
                        className={`w-10 h-10 ${resumeDragOver ? 'text-primary-500' : 'text-neutral-400 dark:text-neutral-500'}`}
                        aria-hidden="true"
                      />
                      <div className="text-center">
                        <p className="font-medium text-neutral-900 dark:text-neutral-100">
                          {resumeDragOver ? 'Drop your resume here' : 'Drag & drop your resume'}
                        </p>
                        <p className="text-body-sm text-neutral-500 dark:text-neutral-400 mt-1">
                          or{' '}
                          <span className="text-primary-600 dark:text-primary-400 font-medium underline underline-offset-2">
                            click to browse
                          </span>
                        </p>
                      </div>
                      <input
                        ref={resumeInputRef}
                        type="file"
                        accept=".pdf,.docx"
                        onChange={handleResumePick}
                        className="sr-only"
                        aria-label="Select resume file"
                        id="resume-file-input"
                      />
                    </div>
                  </motion.div>
                )}

                {/* UPLOADING */}
                {resumeState === 'uploading' && (
                  <motion.div
                    key="resume-uploading"
                    initial={{ opacity: 0, y: 8 }}
                    animate={{ opacity: 1, y: 0 }}
                    exit={{ opacity: 0 }}
                    transition={{ duration: 0.2 }}
                    className="flex items-center gap-4 p-6 rounded-xl bg-primary-50/50 dark:bg-primary-900/10 border border-primary-200 dark:border-primary-800/30"
                  >
                    <Loader2 className="w-6 h-6 text-primary-600 dark:text-primary-400 animate-spin flex-shrink-0" aria-hidden="true" />
                    <div className="min-w-0 flex-1">
                      <p className="font-medium text-neutral-900 dark:text-neutral-100 truncate">{resumeFile?.name}</p>
                      <p className="text-body-sm text-neutral-500 dark:text-neutral-400">Extracting structured information & skills…</p>
                    </div>
                    <span className="badge-primary">{resumeFile?.type}</span>
                  </motion.div>
                )}

                {/* SUCCESS: Structured Resume View */}
                {resumeState === 'success' && resumeProfile && (
                  <motion.div
                    key="resume-success"
                    initial={{ opacity: 0, y: 8 }}
                    animate={{ opacity: 1, y: 0 }}
                    exit={{ opacity: 0 }}
                    transition={{ duration: 0.2 }}
                    className="space-y-6"
                  >
                    {/* Header banner with candidate contact info */}
                    <div className="rounded-xl border border-accent-200 dark:border-accent-800/30 bg-accent-50/40 dark:bg-accent-900/10 p-5">
                      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
                        <div className="flex items-center gap-3.5">
                          <div className="w-11 h-11 rounded-full bg-accent-100 dark:bg-accent-900/30 flex items-center justify-center flex-shrink-0">
                            <Check className="w-6 h-6 text-accent-600 dark:text-accent-400" aria-hidden="true" />
                          </div>
                          <div>
                            <h3 className="text-heading-sm font-bold text-neutral-950 dark:text-neutral-50">
                              {resumeProfile.contact.name || resumeProfile.filename}
                            </h3>
                            <p className="text-body-sm text-accent-700 dark:text-accent-400 font-medium flex items-center gap-1.5 mt-0.5">
                              <CheckCircle2 className="w-4 h-4" /> Structured Profile Extracted
                            </p>
                          </div>
                        </div>

                        <div className="flex flex-wrap items-center gap-2 text-body-sm">
                          {resumeProfile.total_years_experience !== null && (
                            <span className="badge-neutral flex items-center gap-1">
                              <Clock className="w-3.5 h-3.5 text-neutral-500" />
                              ~{resumeProfile.total_years_experience} yrs exp
                            </span>
                          )}
                          <span className="badge-primary">{resumeFile?.type || 'DOC'}</span>
                        </div>
                      </div>

                      {/* Contact chips */}
                      <div className="mt-4 pt-3 border-t border-accent-200/60 dark:border-accent-800/30 flex flex-wrap gap-3 text-body-sm text-neutral-600 dark:text-neutral-400">
                        {resumeProfile.contact.email && (
                          <div className="inline-flex items-center gap-1.5">
                            <Mail className="w-3.5 h-3.5 text-neutral-400" />
                            <span>{resumeProfile.contact.email}</span>
                          </div>
                        )}
                        {resumeProfile.contact.phone && (
                          <div className="inline-flex items-center gap-1.5">
                            <Phone className="w-3.5 h-3.5 text-neutral-400" />
                            <span>{resumeProfile.contact.phone}</span>
                          </div>
                        )}
                        {resumeProfile.contact.location && (
                          <div className="inline-flex items-center gap-1.5">
                            <MapPin className="w-3.5 h-3.5 text-neutral-400" />
                            <span>{resumeProfile.contact.location}</span>
                          </div>
                        )}
                        {resumeProfile.contact.linkedin && (
                          <a
                            href={resumeProfile.contact.linkedin}
                            target="_blank"
                            rel="noopener noreferrer"
                            className="inline-flex items-center gap-1.5 text-primary-600 dark:text-primary-400 hover:underline"
                          >
                            <Linkedin className="w-3.5 h-3.5" />
                            LinkedIn
                          </a>
                        )}
                        {resumeProfile.contact.github && (
                          <a
                            href={resumeProfile.contact.github}
                            target="_blank"
                            rel="noopener noreferrer"
                            className="inline-flex items-center gap-1.5 text-primary-600 dark:text-primary-400 hover:underline"
                          >
                            <Github className="w-3.5 h-3.5" />
                            GitHub
                          </a>
                        )}
                        {resumeProfile.contact.portfolio && (
                          <a
                            href={resumeProfile.contact.portfolio}
                            target="_blank"
                            rel="noopener noreferrer"
                            className="inline-flex items-center gap-1.5 text-primary-600 dark:text-primary-400 hover:underline"
                          >
                            <Globe className="w-3.5 h-3.5" />
                            Portfolio
                          </a>
                        )}
                      </div>
                    </div>

                    {/* Navigation Tabs for details */}
                    <div className="border-b border-neutral-200 dark:border-neutral-800 flex gap-2 overflow-x-auto pb-1" role="tablist">
                      <button
                        type="button"
                        role="tab"
                        aria-selected={resumeActiveTab === 'skills'}
                        onClick={() => setResumeActiveTab('skills')}
                        className={`px-4 py-2 rounded-lg text-body-sm font-medium transition-all flex items-center gap-2 ${
                          resumeActiveTab === 'skills'
                            ? 'bg-primary-50 dark:bg-primary-900/30 text-primary-600 dark:text-primary-400'
                            : 'text-neutral-600 dark:text-neutral-400 hover:text-neutral-900 dark:hover:text-neutral-100'
                        }`}
                      >
                        <Layers className="w-4 h-4" />
                        Skills ({resumeProfile.skills.length})
                      </button>

                      {resumeProfile.experience.length > 0 && (
                        <button
                          type="button"
                          role="tab"
                          aria-selected={resumeActiveTab === 'experience'}
                          onClick={() => setResumeActiveTab('experience')}
                          className={`px-4 py-2 rounded-lg text-body-sm font-medium transition-all flex items-center gap-2 ${
                            resumeActiveTab === 'experience'
                              ? 'bg-primary-50 dark:bg-primary-900/30 text-primary-600 dark:text-primary-400'
                              : 'text-neutral-600 dark:text-neutral-400 hover:text-neutral-900 dark:hover:text-neutral-100'
                          }`}
                        >
                          <Briefcase className="w-4 h-4" />
                          Experience ({resumeProfile.experience.length})
                        </button>
                      )}

                      {resumeProfile.education.length > 0 && (
                        <button
                          type="button"
                          role="tab"
                          aria-selected={resumeActiveTab === 'education'}
                          onClick={() => setResumeActiveTab('education')}
                          className={`px-4 py-2 rounded-lg text-body-sm font-medium transition-all flex items-center gap-2 ${
                            resumeActiveTab === 'education'
                              ? 'bg-primary-50 dark:bg-primary-900/30 text-primary-600 dark:text-primary-400'
                              : 'text-neutral-600 dark:text-neutral-400 hover:text-neutral-900 dark:hover:text-neutral-100'
                          }`}
                        >
                          <GraduationCap className="w-4 h-4" />
                          Education ({resumeProfile.education.length})
                        </button>
                      )}

                      {resumeProfile.projects.length > 0 && (
                        <button
                          type="button"
                          role="tab"
                          aria-selected={resumeActiveTab === 'projects'}
                          onClick={() => setResumeActiveTab('projects')}
                          className={`px-4 py-2 rounded-lg text-body-sm font-medium transition-all flex items-center gap-2 ${
                            resumeActiveTab === 'projects'
                              ? 'bg-primary-50 dark:bg-primary-900/30 text-primary-600 dark:text-primary-400'
                              : 'text-neutral-600 dark:text-neutral-400 hover:text-neutral-900 dark:hover:text-neutral-100'
                          }`}
                        >
                          <FolderGit2 className="w-4 h-4" />
                          Projects ({resumeProfile.projects.length})
                        </button>
                      )}
                    </div>

                    {/* TAB CONTENT */}
                    <div className="py-2">
                      {resumeActiveTab === 'skills' && (
                        <div className="space-y-4">
                          {Object.entries({
                            'Programming Languages': resumeProfile.categorized_skills.programming_languages,
                            'Frameworks & Libraries': resumeProfile.categorized_skills.frameworks_and_libraries,
                            'Databases': resumeProfile.categorized_skills.databases,
                            'Cloud & DevOps': resumeProfile.categorized_skills.cloud_and_devops,
                            'AI / ML & Data Science': resumeProfile.categorized_skills.ai_and_ml,
                            'Developer Tools': resumeProfile.categorized_skills.developer_tools,
                            'Soft Skills': resumeProfile.categorized_skills.soft_skills,
                            'Other Skills': resumeProfile.categorized_skills.other,
                          }).map(([categoryName, skillList]) => {
                            if (!skillList || skillList.length === 0) return null
                            return (
                              <div key={categoryName} className="p-3.5 rounded-lg bg-neutral-100/60 dark:bg-neutral-800/30 border border-neutral-200/60 dark:border-neutral-700/40">
                                <h4 className="text-caption font-semibold text-neutral-500 uppercase tracking-wider mb-2">
                                  {categoryName}
                                </h4>
                                <div className="flex flex-wrap gap-2">
                                  {skillList.map((skill) => (
                                    <span
                                      key={skill}
                                      className="px-2.5 py-1 rounded-md text-body-sm font-medium bg-white dark:bg-neutral-700 text-neutral-900 dark:text-neutral-100 border border-neutral-200 dark:border-neutral-600 shadow-sm"
                                    >
                                      {skill}
                                    </span>
                                  ))}
                                </div>
                              </div>
                            )
                          })}
                        </div>
                      )}

                      {resumeActiveTab === 'experience' && (
                        <div className="space-y-4">
                          {resumeProfile.experience.map((exp, idx) => (
                            <div key={idx} className="p-4 rounded-xl border border-neutral-200 dark:border-neutral-700/60 bg-white dark:bg-neutral-800/40 space-y-2">
                              <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-1">
                                <div>
                                  <h4 className="font-bold text-neutral-900 dark:text-neutral-100 text-body">
                                    {exp.role || 'Position'}
                                  </h4>
                                  {exp.company && (
                                    <p className="text-body-sm text-primary-600 dark:text-primary-400 font-medium">
                                      {exp.company}
                                    </p>
                                  )}
                                </div>
                                {(exp.start_date || exp.end_date) && (
                                  <span className="text-caption px-2.5 py-1 rounded-full bg-neutral-100 dark:bg-neutral-700 text-neutral-600 dark:text-neutral-300 w-fit">
                                    {exp.start_date || ''} – {exp.end_date || ''} {exp.duration ? `(${exp.duration})` : ''}
                                  </span>
                                )}
                              </div>
                              {exp.responsibilities.length > 0 && (
                                <ul className="list-disc list-inside text-body-sm text-neutral-600 dark:text-neutral-300 space-y-1 pt-1">
                                  {exp.responsibilities.slice(0, 4).map((bullet, bIdx) => (
                                    <li key={bIdx} className="leading-relaxed">
                                      {bullet}
                                    </li>
                                  ))}
                                </ul>
                              )}
                            </div>
                          ))}
                        </div>
                      )}

                      {resumeActiveTab === 'education' && (
                        <div className="space-y-3">
                          {resumeProfile.education.map((edu, idx) => (
                            <div key={idx} className="p-4 rounded-xl border border-neutral-200 dark:border-neutral-700/60 bg-white dark:bg-neutral-800/40 flex items-start justify-between">
                              <div>
                                <h4 className="font-bold text-neutral-900 dark:text-neutral-100 text-body">
                                  {edu.degree || 'Degree'}
                                </h4>
                                {edu.field_of_study && (
                                  <p className="text-body-sm text-primary-600 dark:text-primary-400 font-medium">
                                    {edu.field_of_study}
                                  </p>
                                )}
                                {edu.institution && (
                                  <p className="text-body-sm text-neutral-600 dark:text-neutral-400 mt-0.5">
                                    {edu.institution}
                                  </p>
                                )}
                              </div>
                              <div className="text-right">
                                {(edu.start_date || edu.end_date) && (
                                  <span className="text-caption text-neutral-500 block">
                                    {edu.start_date ? `${edu.start_date} – ` : ''}{edu.end_date || ''}
                                  </span>
                                )}
                                {edu.gpa && (
                                  <span className="badge-accent text-caption mt-1 inline-block">
                                    GPA: {edu.gpa}
                                  </span>
                                )}
                              </div>
                            </div>
                          ))}
                        </div>
                      )}

                      {resumeActiveTab === 'projects' && (
                        <div className="space-y-3">
                          {resumeProfile.projects.map((proj, idx) => (
                            <div key={idx} className="p-4 rounded-xl border border-neutral-200 dark:border-neutral-700/60 bg-white dark:bg-neutral-800/40 space-y-2">
                              <div className="flex items-center justify-between">
                                <h4 className="font-bold text-neutral-900 dark:text-neutral-100 text-body">
                                  {proj.name}
                                </h4>
                                {proj.link && (
                                  <a
                                    href={proj.link}
                                    target="_blank"
                                    rel="noopener noreferrer"
                                    className="text-caption text-primary-600 dark:text-primary-400 hover:underline"
                                  >
                                    View Project →
                                  </a>
                                )}
                              </div>
                              {proj.description && (
                                <p className="text-body-sm text-primary-600 dark:text-primary-400 font-medium">
                                  {proj.description}
                                </p>
                              )}
                              {proj.bullet_points && proj.bullet_points.length > 0 && (
                                <ul className="list-disc list-inside text-body-sm text-neutral-600 dark:text-neutral-300 space-y-1 pt-1">
                                  {proj.bullet_points.map((bullet, bIdx) => (
                                    <li key={bIdx} className="leading-relaxed">
                                      {bullet}
                                    </li>
                                  ))}
                                </ul>
                              )}
                              {proj.technologies && proj.technologies.length > 0 && (
                                <div className="flex flex-wrap gap-1.5 pt-1">
                                  {proj.technologies.map((t) => (
                                    <span key={t} className="badge-neutral text-caption font-medium">
                                      {t}
                                    </span>
                                  ))}
                                </div>
                              )}
                            </div>
                          ))}
                        </div>
                      )}
                    </div>
                  </motion.div>
                )}
              </AnimatePresence>
            </section>

            {/* ============================================ */}
            {/*  JOB DESCRIPTION SECTION                      */}
            {/* ============================================ */}
            <section className="card-elevated p-6 lg:p-8" aria-labelledby="jd-heading">
              <div className="flex items-center justify-between mb-6">
                <div className="flex items-center gap-3">
                  <div className="w-10 h-10 rounded-xl bg-pink-100 flex items-center justify-center">
                    <FileText className="w-5 h-5 text-pink-600" aria-hidden="true" />
                  </div>
                  <div>
                    <h2 id="jd-heading" className="text-heading-sm font-bold text-neutral-950 dark:text-neutral-50">
                      Job Description
                    </h2>
                    <p className="text-body-sm text-neutral-500 dark:text-neutral-400">Paste text or upload a document</p>
                  </div>
                </div>
                {(jdState !== 'idle' || jdText.length > 0) && (
                  <button
                    type="button"
                    onClick={resetJd}
                    className="btn-ghost text-body-sm text-neutral-500 hover:text-red-500 dark:hover:text-red-400 gap-1.5 px-3 py-1.5"
                    aria-label="Clear job description"
                  >
                    <Trash2 className="w-4 h-4" aria-hidden="true" />
                    Clear
                  </button>
                )}
              </div>

              <AnimatePresence mode="wait">
                {/* SUCCESS: Structured Job Profile View */}
                {jdState === 'success' && jdProfile && (
                  <motion.div
                    key="jd-success"
                    initial={{ opacity: 0, y: 8 }}
                    animate={{ opacity: 1, y: 0 }}
                    exit={{ opacity: 0 }}
                    transition={{ duration: 0.2 }}
                    className="space-y-6"
                  >
                    {/* Header banner with title & company */}
                    <div className="rounded-xl border border-accent-200 dark:border-accent-800/30 bg-accent-50/40 dark:bg-accent-900/10 p-5">
                      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
                        <div className="flex items-center gap-3.5">
                          <div className="w-11 h-11 rounded-full bg-accent-100 dark:bg-accent-900/30 flex items-center justify-center flex-shrink-0">
                            <Check className="w-6 h-6 text-accent-600 dark:text-accent-400" aria-hidden="true" />
                          </div>
                          <div>
                            <h3 className="text-heading-sm font-bold text-neutral-950 dark:text-neutral-50">
                              {jdProfile.title || 'Job Requirements'}
                            </h3>
                            {jdProfile.company && (
                              <p className="text-body-sm text-primary-600 dark:text-primary-400 font-semibold">
                                {jdProfile.company}
                              </p>
                            )}
                          </div>
                        </div>

                        <div className="flex flex-wrap items-center gap-2 text-body-sm">
                          {jdProfile.experience_requirements?.min_years != null && (
                            <span className="badge-neutral flex items-center gap-1">
                              <Clock className="w-3.5 h-3.5 text-neutral-500" />
                              {jdProfile.experience_requirements?.min_years}+ yrs exp
                            </span>
                          )}
                          {jdProfile.education_requirements?.degree_level && (
                            <span className="badge-neutral flex items-center gap-1">
                              <GraduationCap className="w-3.5 h-3.5 text-neutral-500" />
                              {jdProfile.education_requirements.degree_level}
                            </span>
                          )}
                        </div>
                      </div>
                    </div>

                    {/* Requirements Breakdown: Required vs Preferred Skills */}
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                      {/* Required Skills */}
                      <div className="p-4 rounded-xl bg-primary-50/40 dark:bg-primary-950/20 border border-primary-200 dark:border-primary-800/40 space-y-2">
                        <h4 className="font-bold text-primary-950 dark:text-primary-100 text-body flex items-center gap-1.5">
                          <Sparkles className="w-4 h-4 text-primary-600 dark:text-primary-400" />
                          Required Skills ({jdProfile.required_skills.length})
                        </h4>
                        <div className="flex flex-wrap gap-2 pt-1">
                          {jdProfile.required_skills.length > 0 ? (
                            jdProfile.required_skills.map((s) => (
                              <span key={s.canonical_name} className="badge-primary font-medium">
                                {s.canonical_name}
                              </span>
                            ))
                          ) : (
                            <p className="text-caption text-neutral-400">No explicit required skills detected</p>
                          )}
                        </div>
                      </div>

                      {/* Preferred Skills */}
                      <div className="p-4 rounded-xl bg-neutral-100/60 dark:bg-neutral-800/30 border border-neutral-200 dark:border-neutral-700/50 space-y-2">
                        <h4 className="font-bold text-neutral-900 dark:text-neutral-100 text-body">
                          Preferred / Bonus Skills ({jdProfile.preferred_skills.length})
                        </h4>
                        <div className="flex flex-wrap gap-2 pt-1">
                          {jdProfile.preferred_skills.length > 0 ? (
                            jdProfile.preferred_skills.map((s) => (
                              <span key={s.canonical_name} className="badge-neutral font-medium">
                                {s.canonical_name}
                              </span>
                            ))
                          ) : (
                            <p className="text-caption text-neutral-400">No explicit bonus skills detected</p>
                          )}
                        </div>
                      </div>

                      {/* Alternative Skill Choice Groups */}
                      {jdProfile.alternative_skill_groups && jdProfile.alternative_skill_groups.length > 0 && (
                        <div className="p-4 rounded-xl bg-amber-50/40 dark:bg-amber-950/20 border border-amber-200 dark:border-amber-800/30 space-y-2">
                          <h4 className="font-bold text-amber-900 dark:text-amber-200 text-body">
                            Alternative Skill Requirements ({jdProfile.alternative_skill_groups.length})
                          </h4>
                          <div className="flex flex-wrap gap-2 pt-1">
                            {jdProfile.alternative_skill_groups.map((ag, idx) => (
                              <span
                                key={idx}
                                className="px-3 py-1 rounded-full text-caption font-medium bg-amber-100 dark:bg-amber-900/30 text-amber-800 dark:text-amber-300 border border-amber-300 dark:border-amber-700/50"
                              >
                                🔀 {ag.name} ({ag.is_required ? 'Required' : 'Preferred'})
                              </span>
                            ))}
                          </div>
                        </div>
                      )}
                    </div>
                  </motion.div>
                )}

                {/* IDLE / INPUT */}
                {(jdState === 'idle' || jdState === 'selected') && (
                  <motion.div key="jd-input" initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }} transition={{ duration: 0.2 }}>
                    <div className="flex items-center gap-1 p-1 rounded-lg bg-neutral-100 dark:bg-neutral-800 mb-4 w-fit" role="tablist">
                      <button
                        type="button"
                        role="tab"
                        aria-selected={jdMode === 'text'}
                        onClick={() => {
                          setJdMode('text')
                          setJdFile(null)
                          setJdError(null)
                          if (jdState !== 'idle') setJdState('idle')
                        }}
                        className={`px-4 py-2 rounded-md text-body-sm font-medium transition-all ${
                          jdMode === 'text'
                            ? 'bg-white dark:bg-neutral-700 text-neutral-900 dark:text-neutral-100 shadow-sm'
                            : 'text-neutral-500 dark:text-neutral-400 hover:text-neutral-700 dark:hover:text-neutral-200'
                        }`}
                      >
                        Paste Text
                      </button>
                      <button
                        type="button"
                        role="tab"
                        aria-selected={jdMode === 'file'}
                        onClick={() => {
                          setJdMode('file')
                          setJdText('')
                          setJdError(null)
                          if (jdState !== 'idle') setJdState('idle')
                        }}
                        className={`px-4 py-2 rounded-md text-body-sm font-medium transition-all ${
                          jdMode === 'file'
                            ? 'bg-white dark:bg-neutral-700 text-neutral-900 dark:text-neutral-100 shadow-sm'
                            : 'text-neutral-500 dark:text-neutral-400 hover:text-neutral-700 dark:hover:text-neutral-200'
                        }`}
                      >
                        Upload File
                      </button>
                    </div>

                    {jdMode === 'text' && (
                      <div>
                        <textarea
                          id="jd-textarea"
                          value={jdText}
                          onChange={(e) => {
                            if (e.target.value.length <= MAX_JD_CHARS) {
                              setJdText(e.target.value)
                            }
                          }}
                          placeholder="Paste the job description here…"
                          rows={8}
                          className="input resize-y min-h-[120px] font-normal"
                          aria-label="Job description text"
                          disabled={false}
                        />
                        <div className="flex items-center justify-between mt-2">
                          <span className="text-caption text-neutral-400 dark:text-neutral-500">
                            {jdText.length.toLocaleString()} / {MAX_JD_CHARS.toLocaleString()} characters
                            {jdText.length === 0 && (
                              <button type="button" onClick={() => setJdText(EXAMPLE_JD)} className="link ml-3">
                                Use an example job
                              </button>
                            )}
                          </span>
                          <button
                            type="button"
                            onClick={submitJdText}
                            disabled={jdText.trim().length === 0}
                            className="btn-primary text-body-sm px-4 py-2"
                          >
                            Extract Job Requirements
                          </button>
                        </div>
                      </div>
                    )}

                    {jdMode === 'file' && (
                      <div>
                        <button
                          type="button"
                          onClick={() => jdInputRef.current?.click()}
                          className="w-full flex flex-col items-center justify-center gap-2 p-8 rounded-xl border-2 border-dashed border-neutral-300 dark:border-neutral-700 hover:border-primary-400 dark:hover:border-primary-500 hover:bg-neutral-50 dark:hover:bg-neutral-800/50 transition-all cursor-pointer"
                          aria-label="Select job description file"
                        >
                          <File className="w-8 h-8 text-neutral-400 dark:text-neutral-500" aria-hidden="true" />
                          <p className="font-medium text-neutral-900 dark:text-neutral-100">Click to select a file</p>
                          <p className="text-body-sm text-neutral-500 dark:text-neutral-400">PDF or DOCX, max 10 MB</p>
                        </button>
                        <input
                          ref={jdInputRef}
                          type="file"
                          accept=".pdf,.docx"
                          onChange={handleJdPick}
                          className="sr-only"
                          aria-label="Select job description file"
                          id="jd-file-input"
                        />
                      </div>
                    )}
                  </motion.div>
                )}
              </AnimatePresence>
            </section>

            {/* ============================================ */}
            {/*  ANALYZE MATCH ACTION BUTTON                  */}
            {/* ============================================ */}
            <div>
              <button
                type="button"
                onClick={handleRunMatch}
                className="btn-primary w-full py-4 text-lg shadow-lg hover:shadow-primary-500/20 active:scale-[0.99] transition-all"
                disabled={!canAnalyze}
              >
                <span className="flex items-center justify-center gap-2.5 font-bold">
                  {isMatching ? (
                    <>
                      <Loader2 className="w-6 h-6 animate-spin" />
                      Computing Multi-Signal Compatibility…
                    </>
                  ) : (
                    <>
                      <Sparkles className="w-6 h-6 text-yellow-300" aria-hidden="true" />
                      {canAnalyze ? 'Analyze Match Compatibility' : 'Extract both documents to analyze match'}
                    </>
                  )}
                </span>
              </button>

              {matchError && (
                <div className="mt-3 p-4 rounded-xl bg-red-500/10 border border-red-500/30 text-red-600 dark:text-red-400 text-body-sm flex items-center gap-2">
                  <AlertCircle className="w-5 h-5 flex-shrink-0" />
                  <span>{matchError}</span>
                </div>
              )}
            </div>

            {/* ============================================ */}
            {/*  PHASE 4: LIVE MATCH RESULTS VIEW             */}
            {/* ============================================ */}
            {matchResult && (
              <motion.div
                ref={matchSectionRef}
                initial={{ opacity: 0, y: 30 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.6, ease: 'easeOut' }}
                className="space-y-6 pt-4"
              >
                {/* 1. TOP COMPATIBILITY HEADER */}
                <div className="card-elevated p-6 lg:p-8 relative overflow-hidden">
                  <div className="flex flex-col lg:flex-row items-start lg:items-center justify-between gap-6">
                    {/* Left: Score Visual & Header Info */}
                    <div className="flex items-center gap-5 sm:gap-6">
                      {/* Circular Gauge */}
                      <div className="relative w-24 h-24 sm:w-28 sm:h-28 flex items-center justify-center flex-shrink-0">
                        <svg className="w-full h-full transform -rotate-90" viewBox="0 0 36 36">
                          <path
                            className="text-neutral-200 dark:text-neutral-800"
                            strokeWidth="3"
                            stroke="currentColor"
                            fill="none"
                            d="M18 2.0845 a 15.9155 15.9155 0 0 1 0 31.831 a 15.9155 15.9155 0 0 1 0 -31.831"
                          />
                          <path
                            style={{
                              stroke: getScoreColor(matchResult.overall_score).ring,
                              strokeDasharray: `${matchResult.overall_score}, 100`,
                            }}
                            strokeWidth="3"
                            strokeDashoffset="0"
                            strokeLinecap="round"
                            fill="none"
                            d="M18 2.0845 a 15.9155 15.9155 0 0 1 0 31.831 a 15.9155 15.9155 0 0 1 0 -31.831"
                          />
                        </svg>
                        <div className="absolute flex flex-col items-center justify-center text-center">
                          <span className="text-3xl sm:text-4xl font-extrabold text-neutral-900 dark:text-neutral-50 tracking-tight leading-none">
                            {Math.round(matchResult.overall_score)}
                          </span>
                          <span className="text-[10px] sm:text-caption font-semibold text-neutral-400 dark:text-neutral-500 uppercase mt-0.5">/ 100</span>
                        </div>
                      </div>

                      {/* Title & Status */}
                      <div className="space-y-1.5">
                        <div className="flex items-center gap-2">
                          <span className={`inline-flex items-center gap-1.5 px-2.5 py-0.5 rounded-full text-xs font-semibold border ${getScoreColor(matchResult.overall_score).bg} ${getScoreColor(matchResult.overall_score).text} ${getScoreColor(matchResult.overall_score).border}`}>
                            <span className="w-1.5 h-1.5 rounded-full" style={{ backgroundColor: getScoreColor(matchResult.overall_score).ring }} />
                            {matchResult.match_level}
                          </span>
                        </div>
                        <h2 className="text-xl sm:text-2xl font-bold text-neutral-900 dark:text-neutral-50 tracking-tight">
                          Resume–Job Compatibility
                        </h2>
                        <p className="text-xs sm:text-body-sm text-neutral-500 dark:text-neutral-400 max-w-lg leading-relaxed">
                          Multi-signal compatibility evaluated across technical requirements, semantic alignment, and candidate experience.
                        </p>
                      </div>
                    </div>

                    {/* Right: Key Metric Badges */}
                    <div className="flex flex-wrap sm:flex-nowrap items-center gap-3 w-full lg:w-auto pt-2 lg:pt-0 border-t lg:border-t-0 border-neutral-200/60 dark:border-neutral-800">
                      <div className="flex-1 sm:flex-initial px-4 py-3 rounded-xl bg-neutral-50 dark:bg-neutral-800/50 border border-neutral-200/70 dark:border-neutral-700/60 text-center min-w-[130px]">
                        <span className="text-[11px] font-medium text-neutral-500 dark:text-neutral-400 uppercase tracking-wider block">Req Skills</span>
                        <div className="flex items-center justify-center gap-1.5 mt-0.5">
                          <span className="text-base sm:text-lg font-bold text-neutral-900 dark:text-neutral-100">
                            {matchResult.skill_analysis.matched_required_skills.length + matchResult.skill_analysis.missing_required_skills.length > 0
                              ? `${matchResult.skill_analysis.matched_required_skills.length} / ${matchResult.skill_analysis.matched_required_skills.length + matchResult.skill_analysis.missing_required_skills.length}`
                              : 'None found'}
                          </span>
                          {matchResult.skill_analysis.matched_required_skills.length + matchResult.skill_analysis.missing_required_skills.length > 0 && (
                            <span className="text-xs text-neutral-400 font-medium">({Math.round(matchResult.skill_analysis.required_coverage_pct)}%)</span>
                          )}
                        </div>
                      </div>

                      <div className="flex-1 sm:flex-initial px-4 py-3 rounded-xl bg-neutral-50 dark:bg-neutral-800/50 border border-neutral-200/70 dark:border-neutral-700/60 text-center min-w-[130px]">
                        <span className="text-[11px] font-medium text-neutral-500 dark:text-neutral-400 uppercase tracking-wider block">Experience</span>
                        <span className="text-base sm:text-lg font-bold text-neutral-900 dark:text-neutral-100 flex items-center justify-center gap-1 mt-0.5">
                          {matchResult.experience_analysis.meets_requirement ? (
                            <>
                              <CheckCircle2 className="w-4 h-4 text-emerald-500" />
                              <span>Meets</span>
                            </>
                          ) : (
                            <>
                              <AlertCircle className="w-4 h-4 text-amber-500" />
                              <span>Gap</span>
                            </>
                          )}
                        </span>
                      </div>
                    </div>
                  </div>
                </div>

                {/* 2. COMPONENT SCORE BREAKDOWN BARS (UNCHANGED) */}
                <div className="card-elevated p-6 lg:p-8 space-y-5">
                  <div className="flex items-center justify-between">
                    <h3 className="text-heading-sm font-bold text-neutral-950 dark:text-neutral-50 flex items-center gap-2">
                      <BarChart3 className="w-5 h-5 text-blue-500" />
                      Score Component Breakdown
                    </h3>
                    <span className="text-caption text-neutral-400 font-mono">Weighted Multi-Signal Model</span>
                  </div>

                  <div className="grid grid-cols-1 md:grid-cols-2 gap-x-8 gap-y-4">
                    {[
                      { label: 'Structured Skill Match', color: 'bg-blue-500', weight: '35%', score: matchResult.score_breakdown.skills_score, pts: matchResult.score_breakdown.skills_weighted },
                      { label: 'Dense Semantic Similarity', color: 'bg-pink-500', weight: '25%', score: matchResult.score_breakdown.semantic_score, pts: matchResult.score_breakdown.semantic_weighted },
                      { label: 'TF-IDF Lexical Match', color: 'bg-amber-500', weight: '20%', score: matchResult.score_breakdown.tfidf_score, pts: matchResult.score_breakdown.tfidf_weighted },
                      { label: 'Experience Evaluation', color: 'bg-emerald-500', weight: '10%', score: matchResult.score_breakdown.experience_score, pts: matchResult.score_breakdown.experience_weighted },
                      { label: 'Education Alignment', color: 'bg-violet-500', weight: '5%', score: matchResult.score_breakdown.education_score, pts: matchResult.score_breakdown.education_weighted },
                      { label: 'Domain Keyword Coverage', color: 'bg-cyan-500', weight: '5%', score: matchResult.score_breakdown.keyword_score, pts: matchResult.score_breakdown.keyword_weighted },
                    ].map((item) => (
                      <div key={item.label} className="space-y-1.5">
                        <div className="flex justify-between text-body-sm">
                          <span className="font-medium text-neutral-800 dark:text-neutral-200">
                            {item.label} <span className="text-neutral-400 text-caption font-normal">({item.weight})</span>
                          </span>
                          <span className="font-bold text-neutral-900 dark:text-neutral-100 font-mono">
                            {Math.round(item.score)}% <span className="text-neutral-400 font-normal text-caption">({item.pts} pts)</span>
                          </span>
                        </div>
                        <div className="w-full h-2.5 rounded-full bg-neutral-200 dark:bg-neutral-800 overflow-hidden">
                          <motion.div
                            initial={{ width: 0 }}
                            animate={{ width: `${item.score}%` }}
                            transition={{ duration: 0.8, ease: 'easeOut' }}
                            className={`h-full rounded-full ${item.color}`}
                          />
                        </div>
                      </div>
                    ))}
                  </div>
                </div>

                {/* 3. SKILL REQUIREMENT COMPARISON MATRIX */}
                <div className="card-elevated p-6 lg:p-8 space-y-6">
                  {/* Section Header with Requirement Count */}
                  <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 pb-4 border-b border-neutral-200 dark:border-neutral-800">
                    <div className="space-y-1">
                      <h3 className="text-lg font-bold text-neutral-900 dark:text-neutral-50 flex items-center gap-2">
                        <Target className="w-5 h-5 text-pink-500" />
                        Skill Requirement Comparison
                      </h3>
                      <p className="text-xs text-neutral-500 dark:text-neutral-400">
                        Direct status breakdown of technical qualifications explicitly requested by the job description.
                      </p>
                    </div>

                    {/* Required Skills Counter Badge */}
                    <div className="inline-flex items-center gap-2 px-3.5 py-1.5 rounded-lg bg-neutral-100 dark:bg-neutral-800/80 border border-neutral-200 dark:border-neutral-700/80 self-start sm:self-auto">
                      <span className="text-xs font-semibold text-neutral-600 dark:text-neutral-300">Required Skills:</span>
                      <span className="text-xs font-bold text-neutral-900 dark:text-neutral-100 font-mono">
                        {matchResult.skill_analysis.matched_required_skills.length} of {matchResult.skill_analysis.matched_required_skills.length + matchResult.skill_analysis.missing_required_skills.length} matched
                      </span>
                      <span className="text-[11px] text-neutral-400 dark:text-neutral-500">
                        ({Math.round(matchResult.skill_analysis.required_coverage_pct)}%)
                      </span>
                    </div>
                  </div>

                  {/* Unified Status Columns */}
                  <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
                    {/* MATCHED REQUIRED */}
                    <div className="space-y-3">
                      <div className="flex items-center justify-between">
                        <h4 className="text-xs font-bold tracking-wider uppercase text-emerald-700 dark:text-emerald-400 flex items-center gap-1.5">
                          <CheckCircle2 className="w-4 h-4 text-emerald-500" />
                          MATCHED ({matchResult.skill_analysis.matched_required_skills.length})
                        </h4>
                        <span className="text-[11px] text-neutral-400">Directly verified</span>
                      </div>

                      <div className="p-3.5 rounded-xl bg-neutral-50/70 dark:bg-neutral-800/30 border border-neutral-200/80 dark:border-neutral-800 space-y-2 min-h-[120px]">
                        {matchResult.skill_analysis.matched_required_skills.length > 0 ? (
                          <div className="flex flex-wrap gap-2">
                            {matchResult.skill_analysis.matched_required_skills.map((s) => {
                              const isExpanded = expandedEvidenceSkill === s.canonical_name
                              return (
                                <div key={s.canonical_name} className="w-full">
                                  <button
                                    type="button"
                                    onClick={() => setExpandedEvidenceSkill(isExpanded ? null : s.canonical_name)}
                                    className="w-full text-left inline-flex items-center justify-between gap-2 px-3 py-2 rounded-lg text-xs font-medium bg-emerald-500/10 hover:bg-emerald-500/15 text-emerald-800 dark:text-emerald-300 border border-emerald-500/25 transition-colors group"
                                  >
                                    <span className="flex items-center gap-1.5 font-semibold">
                                      <Check className="w-3.5 h-3.5 text-emerald-600 dark:text-emerald-400 flex-shrink-0" />
                                      {s.canonical_name}
                                    </span>
                                    {s.source_section && (
                                      <span className="text-[10px] text-emerald-600/80 dark:text-emerald-400/80 group-hover:underline">
                                        {isExpanded ? 'Hide evidence' : 'View evidence'}
                                      </span>
                                    )}
                                  </button>

                                  {/* Inline Evidence Accordion */}
                                  {isExpanded && s.source_section && (
                                    <motion.div
                                      initial={{ opacity: 0, height: 0 }}
                                      animate={{ opacity: 1, height: 'auto' }}
                                      exit={{ opacity: 0, height: 0 }}
                                      className="mt-1 p-2.5 rounded-md bg-white dark:bg-neutral-900 border border-emerald-500/30 text-[11px] text-neutral-700 dark:text-neutral-300 space-y-1 shadow-sm"
                                    >
                                      <p className="font-semibold text-emerald-700 dark:text-emerald-400">
                                        Source: {s.source_section}
                                      </p>
                                      {s.evidence_snippet && (
                                        <p className="italic text-neutral-600 dark:text-neutral-400 leading-normal">
                                          &quot;{s.evidence_snippet}&quot;
                                        </p>
                                      )}
                                    </motion.div>
                                  )}
                                </div>
                              )
                            })}
                          </div>
                        ) : (
                          <p className="text-xs text-neutral-400 dark:text-neutral-500 py-6 text-center">
                            No required skills matched directly
                          </p>
                        )}
                      </div>
                    </div>

                    {/* MISSING REQUIRED */}
                    <div className="space-y-3">
                      <div className="flex items-center justify-between">
                        <h4 className="text-xs font-bold tracking-wider uppercase text-rose-700 dark:text-rose-400 flex items-center gap-1.5">
                          <XCircle className="w-4 h-4 text-rose-500" />
                          MISSING ({matchResult.skill_analysis.missing_required_skills.length})
                        </h4>
                        <span className="text-[11px] text-neutral-400">Not detected</span>
                      </div>

                      <div className="p-3.5 rounded-xl bg-neutral-50/70 dark:bg-neutral-800/30 border border-neutral-200/80 dark:border-neutral-800 space-y-2 min-h-[120px]">
                        {matchResult.skill_analysis.missing_required_skills.length > 0 ? (
                          <div className="flex flex-wrap gap-1.5">
                            {matchResult.skill_analysis.missing_required_skills.map((s) => (
                              <span
                                key={s.canonical_name}
                                className="inline-flex items-center gap-1.5 px-2.5 py-1.5 rounded-lg text-xs font-medium bg-rose-500/10 text-rose-800 dark:text-rose-300 border border-rose-500/20"
                              >
                                <XCircle className="w-3.5 h-3.5 text-rose-500 flex-shrink-0" />
                                {s.canonical_name}
                              </span>
                            ))}
                          </div>
                        ) : (
                          <div className="flex items-center justify-center gap-2 py-6 text-xs text-emerald-600 dark:text-emerald-400 font-medium">
                            <CheckCircle2 className="w-4 h-4" />
                            {matchResult.skill_analysis.matched_required_skills.length > 0
                              ? 'All required skills detected in resume!'
                              : 'No technical skills found in this job description.'}
                          </div>
                        )}
                      </div>
                    </div>

                    {/* PREFERRED SKILLS */}
                    <div className="space-y-3">
                      <div className="flex items-center justify-between">
                        <h4 className="text-xs font-bold tracking-wider uppercase text-neutral-700 dark:text-neutral-300 flex items-center gap-1.5">
                          <Sparkles className="w-4 h-4 text-primary-500" />
                          PREFERRED ({matchResult.skill_analysis.matched_preferred_skills.length} / {matchResult.skill_analysis.matched_preferred_skills.length + matchResult.skill_analysis.missing_preferred_skills.length})
                        </h4>
                        <span className="text-[11px] text-neutral-400">Plus / Bonus</span>
                      </div>

                      <div className="p-3.5 rounded-xl bg-neutral-50/70 dark:bg-neutral-800/30 border border-neutral-200/80 dark:border-neutral-800 space-y-2 min-h-[120px]">
                        <div className="flex flex-wrap gap-1.5">
                          {matchResult.skill_analysis.matched_preferred_skills.map((s) => (
                            <span
                              key={s.canonical_name}
                              className="inline-flex items-center gap-1.5 px-2.5 py-1.5 rounded-lg text-xs font-medium bg-primary-500/10 text-primary-800 dark:text-primary-300 border border-primary-500/20"
                            >
                              <Check className="w-3.5 h-3.5 text-primary-600 dark:text-primary-400" />
                              {s.canonical_name}
                            </span>
                          ))}
                          {matchResult.skill_analysis.missing_preferred_skills.map((s) => (
                            <span
                              key={s.canonical_name}
                              className="inline-flex items-center gap-1.5 px-2.5 py-1.5 rounded-lg text-xs font-medium bg-neutral-100 dark:bg-neutral-800/60 text-neutral-500 dark:text-neutral-400 border border-neutral-200 dark:border-neutral-700/60"
                            >
                              <span className="w-1.5 h-1.5 rounded-full bg-neutral-400 dark:bg-neutral-600" />
                              {s.canonical_name}
                            </span>
                          ))}
                          {matchResult.skill_analysis.matched_preferred_skills.length === 0 && matchResult.skill_analysis.missing_preferred_skills.length === 0 && (
                            <p className="text-xs text-neutral-400 dark:text-neutral-500 py-6 text-center w-full">
                              No preferred skills specified
                            </p>
                          )}
                        </div>
                      </div>
                    </div>
                  </div>
                </div>

                {/* 4. RELATED / SUBSUMED SKILL MATCHES (EVIDENCE PANEL) */}
                {matchResult.skill_analysis.partial_matches.length > 0 && (
                  <div className="card-elevated p-6 lg:p-8 space-y-4">
                    <div className="flex items-center justify-between pb-3 border-b border-neutral-200 dark:border-neutral-800">
                      <div className="space-y-0.5">
                        <h4 className="text-base font-bold text-neutral-900 dark:text-neutral-50 flex items-center gap-2">
                          <Sparkles className="w-4 h-4 text-primary-500" />
                          Related / Subsumed Skill Matches
                        </h4>
                        <p className="text-xs text-neutral-500 dark:text-neutral-400">
                          Recognized semantic relationships providing partial credit without replacing explicit requirements.
                        </p>
                      </div>
                      <span className="text-xs px-2.5 py-1 rounded-md bg-primary-500/10 text-primary-600 dark:text-primary-400 font-semibold border border-primary-500/20">
                        {matchResult.skill_analysis.partial_matches.length} relationship{matchResult.skill_analysis.partial_matches.length > 1 ? 's' : ''}
                      </span>
                    </div>

                    <div className="space-y-3">
                      {matchResult.skill_analysis.partial_matches.map((p, idx) => (
                        <div
                          key={idx}
                          className="p-4 rounded-xl bg-neutral-50/70 dark:bg-neutral-800/30 border border-neutral-200/80 dark:border-neutral-800/80 flex flex-col sm:flex-row sm:items-center justify-between gap-3"
                        >
                          <div className="space-y-1.5">
                            <div className="flex items-center flex-wrap gap-2 text-body-sm">
                              <span className="px-2.5 py-1 rounded-md bg-white dark:bg-neutral-900 font-bold text-primary-600 dark:text-primary-400 border border-neutral-200 dark:border-neutral-700 shadow-sm text-xs">
                                {p.candidate_skill}
                              </span>
                              <span className="text-neutral-400 text-xs font-semibold">satisfies</span>
                              <span className="px-2.5 py-1 rounded-md bg-white dark:bg-neutral-900 font-bold text-neutral-900 dark:text-neutral-100 border border-neutral-200 dark:border-neutral-700 shadow-sm text-xs">
                                {p.required_skill}
                              </span>
                              <span className="text-[10px] uppercase tracking-wider font-semibold px-2 py-0.5 rounded bg-neutral-200/60 dark:bg-neutral-700/60 text-neutral-600 dark:text-neutral-300">
                                Related / Subsumed
                              </span>
                            </div>
                            <p className="text-xs text-neutral-600 dark:text-neutral-400 italic">
                              &quot;{p.relationship}&quot;
                            </p>
                          </div>

                          {p.candidate_evidence && (
                            <div className="sm:text-right flex-shrink-0">
                              <span className="text-[11px] text-neutral-500 dark:text-neutral-400 block font-medium">
                                {p.candidate_evidence}
                              </span>
                            </div>
                          )}
                        </div>
                      ))}
                    </div>
                  </div>
                )}

                {/* 5. ALTERNATIVE SKILL REQUIREMENTS */}
                {matchResult.skill_analysis.alternative_group_matches && matchResult.skill_analysis.alternative_group_matches.length > 0 && (
                  <div className="card-elevated p-6 lg:p-8 space-y-4">
                    <div className="flex items-center justify-between pb-3 border-b border-neutral-200 dark:border-neutral-800">
                      <div className="space-y-0.5">
                        <h4 className="text-base font-bold text-neutral-900 dark:text-neutral-50 flex items-center gap-2">
                          <Layers className="w-4 h-4 text-amber-500" />
                          Alternative Requirements (Choice Groups)
                        </h4>
                        <p className="text-xs text-neutral-500 dark:text-neutral-400">
                          Job requirements where possessing either alternative skill satisfies the qualification.
                        </p>
                      </div>
                    </div>

                    <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                      {matchResult.skill_analysis.alternative_group_matches.map((ag, idx) => (
                        <div
                          key={idx}
                          className="p-4 rounded-xl bg-neutral-50/70 dark:bg-neutral-800/30 border border-neutral-200/80 dark:border-neutral-800 space-y-3"
                        >
                          <div className="flex items-center justify-between">
                            <span className="text-xs font-bold text-neutral-900 dark:text-neutral-100 flex items-center gap-1.5">
                              {ag.group_name}
                            </span>
                            <span className={`text-[10px] uppercase font-bold tracking-wider px-2 py-0.5 rounded-full border ${
                              ag.is_required
                                ? 'bg-neutral-100 dark:bg-neutral-800 text-neutral-700 dark:text-neutral-300 border-neutral-300 dark:border-neutral-700'
                                : 'bg-primary-500/10 text-primary-600 dark:text-primary-400 border-primary-500/20'
                            }`}>
                              {ag.is_required ? 'Required Choice' : 'Preferred Choice'}
                            </span>
                          </div>

                          <div className={`p-3 rounded-lg border flex items-center gap-2.5 text-xs ${
                            ag.satisfied
                              ? 'bg-emerald-500/10 border-emerald-500/20 text-emerald-800 dark:text-emerald-300'
                              : 'bg-rose-500/10 border-rose-500/20 text-rose-800 dark:text-rose-300'
                          }`}>
                            {ag.satisfied ? (
                              <CheckCircle2 className="w-4 h-4 text-emerald-600 dark:text-emerald-400 flex-shrink-0" />
                            ) : (
                              <XCircle className="w-4 h-4 text-rose-600 dark:text-rose-400 flex-shrink-0" />
                            )}
                            <span className="font-medium">
                              {ag.satisfied
                                ? `Satisfied by ${ag.matched_skills.join(', ')}`
                                : `Not satisfied — Need at least one (${ag.missing_skills.join(' or ')})`}
                            </span>
                          </div>

                          {ag.matched_evidence && Object.keys(ag.matched_evidence).length > 0 && (
                            <div className="pt-1 text-[11px] text-neutral-500 dark:text-neutral-400 space-y-0.5">
                              {Object.entries(ag.matched_evidence).map(([skill, ev]) => (
                                <p key={skill}>
                                  <span className="font-semibold text-neutral-700 dark:text-neutral-300">{skill}:</span> {ev}
                                </p>
                              ))}
                            </div>
                          )}
                        </div>
                      ))}
                    </div>
                  </div>
                )}

                {/* 6. WHY THIS SCORE? (EXECUTIVE INSIGHT PANEL) */}
                <div className="card-elevated p-6 lg:p-8 space-y-4">
                  <div className="flex items-center justify-between pb-3 border-b border-neutral-200 dark:border-neutral-800">
                    <div className="space-y-0.5">
                      <h3 className="text-base font-bold text-neutral-900 dark:text-neutral-50 flex items-center gap-2">
                        <HelpCircle className="w-4 h-4 text-violet-500" />
                        Why This Score?
                      </h3>
                      <p className="text-xs text-neutral-500 dark:text-neutral-400">
                        Deterministic synthesis explaining the primary evaluation drivers behind this rating.
                      </p>
                    </div>

                    <span className="text-xs font-semibold px-2.5 py-1 rounded-md bg-neutral-100 dark:bg-neutral-800 text-neutral-700 dark:text-neutral-300 font-mono">
                      {matchResult.match_level} — {matchResult.overall_score.toFixed(1)}/100
                    </span>
                  </div>

                  <div className="space-y-2.5 pt-1">
                    {matchResult.why_this_score.map((item, idx) => (
                      <div key={idx} className="flex items-start gap-3 text-xs sm:text-body-sm text-neutral-700 dark:text-neutral-300 leading-relaxed">
                        <span className="w-1.5 h-1.5 rounded-full bg-primary-500 mt-2 flex-shrink-0" />
                        <span>{item}</span>
                      </div>
                    ))}
                  </div>
                </div>

                {/* 7. ACTIONABLE IMPROVEMENT RECOMMENDATIONS */}
                <div className="card-elevated p-6 lg:p-8 space-y-4">
                  <div className="flex items-center justify-between pb-3 border-b border-neutral-200 dark:border-neutral-800">
                    <div className="space-y-0.5">
                      <h3 className="text-base font-bold text-neutral-900 dark:text-neutral-50 flex items-center gap-2">
                        <Lightbulb className="w-4 h-4 text-amber-500" />
                        Actionable Improvement Recommendations
                      </h3>
                      <p className="text-xs text-neutral-500 dark:text-neutral-400">
                        Prioritized recommendations to bridge qualification gaps and increase ATS match rating.
                      </p>
                    </div>
                  </div>

                  <div className="space-y-3 pt-1">
                    {matchResult.recommendations.map((rec, idx) => {
                      const isCritical = rec.type === 'critical'
                      const isImprovement = rec.type === 'improvement'

                      return (
                        <div
                          key={idx}
                          className={`p-4 rounded-xl border border-neutral-200 dark:border-neutral-800 transition-all ${
                            isCritical
                              ? 'border-l-4 border-l-rose-500 bg-rose-500/[0.03] dark:bg-rose-950/10'
                              : isImprovement
                              ? 'border-l-4 border-l-amber-500 bg-amber-500/[0.03] dark:bg-amber-950/10'
                              : 'border-l-4 border-l-emerald-500 bg-emerald-500/[0.03] dark:bg-emerald-950/10'
                          }`}
                        >
                          <div className="flex items-start gap-3">
                            <div className="mt-0.5 flex-shrink-0">
                              {isCritical ? (
                                <AlertTriangle className="w-4 h-4 text-rose-500" />
                              ) : isImprovement ? (
                                <Lightbulb className="w-4 h-4 text-amber-500" />
                              ) : (
                                <CheckCircle2 className="w-4 h-4 text-emerald-500" />
                              )}
                            </div>
                            <div className="space-y-1">
                              <div className="flex items-center gap-2">
                                <h4 className="font-bold text-neutral-900 dark:text-neutral-100 text-xs sm:text-body-sm">
                                  {rec.title}
                                </h4>
                                <span className={`text-[10px] uppercase tracking-wider font-bold px-1.5 py-0.5 rounded ${
                                  isCritical
                                    ? 'bg-rose-500/10 text-rose-600 dark:text-rose-400'
                                    : isImprovement
                                    ? 'bg-amber-500/10 text-amber-600 dark:text-amber-400'
                                    : 'bg-emerald-500/10 text-emerald-600 dark:text-emerald-400'
                                }`}>
                                  {isCritical ? 'Critical' : isImprovement ? 'Optimization' : 'Strength'}
                                </span>
                              </div>
                              <p className="text-xs text-neutral-600 dark:text-neutral-400 leading-relaxed">
                                {rec.description}
                              </p>
                            </div>
                          </div>
                        </div>
                      )
                    })}
                  </div>
                </div>
              </motion.div>
            )}

            {/* Back link */}
            <div className="text-center pt-4">
              <Link href="/" className="btn-outline inline-flex items-center gap-2">
                <ArrowRight className="w-4 h-4 rotate-180" aria-hidden="true" />
                Back to Home
              </Link>
            </div>
          </div>
        </motion.div>
      </div>
    </div>
  )
}