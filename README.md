# ResumeMatch AI

Upload a resume, paste a job description, and see how well they match: a score out of 100, the skills you have and miss, and the reasons behind the number.

**FastAPI · Sentence Transformers · scikit-learn · Next.js 15 · TypeScript · Tailwind CSS**

## Screenshots

<table>
  <tr>
    <td width="50%"><img src="docs/home.png" alt="Home page"><p align="center"><b>Home page</b></p></td>
    <td width="50%"><img src="docs/upload.png" alt="Resume upload"><p align="center"><b>Resume upload</b></p></td>
  </tr>
</table>

<table>
  <tr>
    <td width="50%"><img src="docs/result.png" alt="Match score"><p align="center"><b>Match score</b></p></td>
    <td width="50%"><img src="docs/skills.png" alt="Skill comparison"><p align="center"><b>Skill comparison</b></p></td>
  </tr>
</table>

Screens shown with a made-up sample resume.

## How the score works

| Signal | Weight | What it measures |
| --- | --- | --- |
| Skill match | 35% | Required and preferred skills, with synonyms normalised (`k8s` → Kubernetes) and "A or B" choices handled |
| Semantic similarity | 25% | Meaning, using `all-MiniLM-L6-v2` sentence embeddings |
| TF-IDF similarity | 20% | Word-level overlap |
| Experience | 10% | Years of experience against the requirement |
| Education | 5% | Degree level against the requirement |
| Keywords | 5% | Key terms from the job that appear in the resume |

If a job description contains no recognised skills, the skill and keyword parts fall back to semantic similarity, so an unrelated job cannot score well by default.

The score is a guide for improving a resume. It does not predict hiring.

## Features

- PDF and DOCX parsing, with file type and size checks
- Extracts skills, education, experience and projects from a resume
- Separates required and preferred skills in a job description
- Explains each score and suggests improvements
- Runs the language model locally, with no external AI API

## Run it locally

You need Python 3.11+ and Node.js 18+.

**Backend** (http://localhost:8000, API docs at `/docs`)

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate        # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

The first analysis downloads the embedding model, so it needs internet and takes longer.

**Frontend** (http://localhost:3000)

```bash
cd frontend
npm install
npm run dev
```

## Tests

```bash
cd backend
python -m pytest
```

70 tests cover document parsing, information extraction, matching and accuracy regressions.

## API

| Method | Endpoint | Description |
| --- | --- | --- |
| GET | `/api/v1/health` | Service health |
| POST | `/api/v1/resumes/analyze` | Structured resume profile |
| POST | `/api/v1/jobs/analyze` | Structured job requirements |
| POST | `/api/v1/matching/analyze` | Match a resume to a job |

## Limitations

- The skill list is mainly technical, so non-tech roles are scored less reliably.
- Scanned (image-only) resumes cannot be read.
- Analyses are not saved.
