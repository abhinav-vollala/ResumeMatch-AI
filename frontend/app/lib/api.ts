/** API client for ResumeMatch AI backend */

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

export interface SkillItem {
  name: string;
  canonical_name: string;
  category: string;
  source_section?: string | null;
  evidence_snippet?: string | null;
}

export interface CategorizedSkills {
  programming_languages: string[];
  frameworks_and_libraries: string[];
  databases: string[];
  cloud_and_devops: string[];
  ai_and_ml: string[];
  developer_tools: string[];
  soft_skills: string[];
  other: string[];
}

export interface ContactInfo {
  name: string | null;
  email: string | null;
  phone: string | null;
  linkedin: string | null;
  github: string | null;
  portfolio: string | null;
  location: string | null;
}

export interface EducationItem {
  degree: string | null;
  field_of_study: string | null;
  institution: string | null;
  start_date: string | null;
  end_date: string | null;
  gpa: string | null;
}

export interface ExperienceItem {
  role: string | null;
  company: string | null;
  location: string | null;
  start_date: string | null;
  end_date: string | null;
  is_current: boolean;
  duration: string | null;
  responsibilities: string[];
  technologies: string[];
}

export interface ProjectItem {
  name: string;
  description: string | null;
  bullet_points: string[];
  technologies: string[];
  link: string | null;
}

export interface CertificationItem {
  name: string;
  issuer: string | null;
  issue_date: string | null;
  credential_id: string | null;
}

export interface ResumeProfileResponse {
  filename: string;
  contact: ContactInfo;
  summary: string | null;
  skills: SkillItem[];
  categorized_skills: CategorizedSkills;
  education: EducationItem[];
  experience: ExperienceItem[];
  projects: ProjectItem[];
  certifications: CertificationItem[];
  achievements: string[];
  total_years_experience: number | null;
  raw_sections: Record<string, string>;
}

export interface ExperienceRequirement {
  min_years: number | null;
  max_years: number | null;
  level: string | null;
  raw_mention: string | null;
}

export interface EducationRequirement {
  degree_level: string | null;
  fields: string[];
  raw_mention: string | null;
}

export interface SkillAlternativeGroup {
  name: string;
  skills: SkillItem[];
  is_required: boolean;
  raw_text: string | null;
}

export interface JobProfileResponse {
  filename: string | null;
  title: string | null;
  company: string | null;
  summary: string | null;
  required_skills: SkillItem[];
  preferred_skills: SkillItem[];
  alternative_skill_groups: SkillAlternativeGroup[];
  soft_skills: string[];
  experience_requirements: ExperienceRequirement | null;
  education_requirements: EducationRequirement | null;
  responsibilities: string[];
  required_qualifications: string[];
  preferred_qualifications: string[];
  tools_and_technologies: string[];
  keywords: string[];
  raw_sections: Record<string, string>;
}

export interface ResumeExtractResponse {
  filename: string;
  file_type: string;
  page_count: number;
  paragraph_count: number;
  character_count: number;
  word_count: number;
  text: string;
  metadata: {
    page_count: number | null;
    paragraph_count: number | null;
    character_count: number;
    word_count: number;
    is_encrypted: boolean | null;
    raw_metadata: Record<string, unknown>;
  };
}

export interface JobDescriptionExtractResponse {
  filename: string;
  file_type: string;
  page_count: number;
  paragraph_count: number;
  character_count: number;
  word_count: number;
  text: string;
  metadata: {
    page_count: number | null;
    paragraph_count: number | null;
    character_count: number;
    word_count: number;
    is_encrypted: boolean | null;
    raw_metadata: Record<string, unknown>;
  };
}

interface ErrorResponse {
  error: string;
  error_code: string;
  detail?: string;
  allowed_types?: string[];
  max_size_mb?: number;
}

async function handleResponse<T>(response: Response): Promise<T> {
  const contentType = response.headers.get('content-type');
  const isJson = contentType?.includes('application/json');
  const data = isJson ? await response.json() : await response.text();

  if (!response.ok) {
    const errorData = data as ErrorResponse;
    throw new Error(
      errorData.detail || errorData.error || `HTTP ${response.status}: ${response.statusText}`
    );
  }

  return data as T;
}

export async function extractResume(
  file: File,
  normalize: boolean = true
): Promise<ResumeExtractResponse> {
  const formData = new FormData();
  formData.append('file', file);
  formData.append('normalize', normalize.toString());

  const response = await fetch(`${API_BASE_URL}/api/v1/resumes/extract`, {
    method: 'POST',
    body: formData,
  });

  return handleResponse<ResumeExtractResponse>(response);
}

export async function analyzeResume(
  file: File,
  normalize: boolean = true
): Promise<ResumeProfileResponse> {
  const formData = new FormData();
  formData.append('file', file);
  formData.append('normalize', normalize.toString());

  const response = await fetch(`${API_BASE_URL}/api/v1/resumes/analyze`, {
    method: 'POST',
    body: formData,
  });

  return handleResponse<ResumeProfileResponse>(response);
}

export async function extractJobDescription(
  text?: string,
  file?: File,
  normalize: boolean = true
): Promise<JobDescriptionExtractResponse> {
  const formData = new FormData();

  if (text && text.trim()) {
    formData.append('text', text);
  }

  if (file) {
    formData.append('file', file);
  }

  formData.append('normalize', normalize.toString());

  const response = await fetch(`${API_BASE_URL}/api/v1/jobs/extract`, {
    method: 'POST',
    body: formData,
  });

  return handleResponse<JobDescriptionExtractResponse>(response);
}

export async function analyzeJobDescription(
  text?: string,
  file?: File,
  normalize: boolean = true
): Promise<JobProfileResponse> {
  const formData = new FormData();

  if (text && text.trim()) {
    formData.append('text', text);
  }

  if (file) {
    formData.append('file', file);
  }

  formData.append('normalize', normalize.toString());

  const response = await fetch(`${API_BASE_URL}/api/v1/jobs/analyze`, {
    method: 'POST',
    body: formData,
  });

  return handleResponse<JobProfileResponse>(response);
}

export interface PartialSkillMatch {
  candidate_skill: string;
  required_skill: string;
  relationship: string;
  candidate_evidence?: string | null;
}

export interface AlternativeGroupMatchResult {
  group_name: string;
  satisfied: boolean;
  is_required: boolean;
  matched_skills: string[];
  missing_skills: string[];
  matched_evidence?: Record<string, string>;
}

export interface SkillMatchResult {
  score: number;
  matched_required_skills: SkillItem[];
  missing_required_skills: SkillItem[];
  matched_preferred_skills: SkillItem[];
  missing_preferred_skills: SkillItem[];
  matched_soft_skills: string[];
  partial_matches: PartialSkillMatch[];
  alternative_group_matches: AlternativeGroupMatchResult[];
  required_coverage_pct: number;
  preferred_coverage_pct: number;
}

export interface ExperienceMatchResult {
  score: number;
  candidate_years: number | null;
  required_min_years: number | null;
  required_max_years: number | null;
  seniority_level: string | null;
  meets_requirement: boolean;
  explanation: string;
}

export interface EducationMatchResult {
  score: number;
  candidate_degree: string | null;
  required_degree: string | null;
  candidate_field: string | null;
  required_fields: string[];
  meets_requirement: boolean;
  explanation: string;
}

export interface KeywordMatchResult {
  score: number;
  matched_keywords: string[];
  missing_keywords: string[];
  coverage_pct: number;
}

export interface ScoreBreakdown {
  skills_score: number;
  semantic_score: number;
  tfidf_score: number;
  experience_score: number;
  education_score: number;
  keyword_score: number;
  skills_weighted: number;
  semantic_weighted: number;
  tfidf_weighted: number;
  experience_weighted: number;
  education_weighted: number;
  keyword_weighted: number;
}

export interface RecommendationItem {
  type: 'critical' | 'improvement' | 'strength';
  title: string;
  description: string;
}

export interface MatchResultResponse {
  overall_score: number;
  match_level: 'Excellent Match' | 'Strong Match' | 'Moderate Match' | 'Fair Match' | 'Low Match';
  score_breakdown: ScoreBreakdown;
  skill_analysis: SkillMatchResult;
  experience_analysis: ExperienceMatchResult;
  education_analysis: EducationMatchResult;
  keyword_analysis: KeywordMatchResult;
  why_this_score: string[];
  recommendations: RecommendationItem[];
  resume_profile: ResumeProfileResponse;
  job_profile: JobProfileResponse;
}

export async function analyzeMatch(
  resumeFile: File,
  jdText?: string,
  jdFile?: File,
  normalize: boolean = true
): Promise<MatchResultResponse> {
  const formData = new FormData();
  formData.append('resume_file', resumeFile);

  if (jdText && jdText.trim()) {
    formData.append('jd_text', jdText);
  }

  if (jdFile) {
    formData.append('jd_file', jdFile);
  }

  formData.append('normalize', normalize.toString());

  const response = await fetch(`${API_BASE_URL}/api/v1/matching/analyze`, {
    method: 'POST',
    body: formData,
  });

  return handleResponse<MatchResultResponse>(response);
}

export async function healthCheck(): Promise<{ status: string; version: string }> {
  const response = await fetch(`${API_BASE_URL}/api/v1/health`);
  return handleResponse<{ status: string; version: string }>(response);
}