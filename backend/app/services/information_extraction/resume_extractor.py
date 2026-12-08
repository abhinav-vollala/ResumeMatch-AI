"""Resume information extraction engine transforming raw text into structured ResumeProfileResponse."""

import re
from typing import List, Optional
from app.schemas.profile import (
    CertificationItem,
    ContactInfo,
    EducationItem,
    ExperienceItem,
    ProjectItem,
    ResumeProfileResponse,
)
from app.services.document_parser.normalization import extract_email, extract_phone
from app.services.information_extraction.normalizer import (
    BULLET_CHARS,
    clean_bullets,
    extract_candidate_name,
    extract_date_range,
    extract_links,
    standardize_degree,
)
from app.services.information_extraction.section_parser import get_section_parser
from app.services.information_extraction.skill_extractor import get_skill_extractor


class ResumeExtractor:
    """Orchestrates structured information extraction from resume text."""

    def __init__(self):
        self.section_parser = get_section_parser()
        self.skill_extractor = get_skill_extractor()

    def extract_profile(self, text: str, filename: str = "resume.pdf") -> ResumeProfileResponse:
        """
        Main pipeline: takes clean resume text and produces a strongly typed ResumeProfileResponse.
        """
        if not text or not text.strip():
            return ResumeProfileResponse(filename=filename)

        # 1. Section Segmentation
        sections = self.section_parser.parse_sections(text)

        # 2. Contact Information
        contact = self._extract_contact(text, sections.get("contact", ""))

        # 3. Summary / Objective
        summary = sections.get("summary")
        if summary:
            # Clean up summary text
            summary = " ".join(summary.split())

        # 4. Skills Extraction (search entire document, with emphasis on skills section)
        skills_text = sections.get("skills", "")
        base_skills = self.skill_extractor.extract_skills(text, source_section="Resume Text")
        if skills_text:
            for s in self.skill_extractor.extract_skills(skills_text, source_section="Skills Section"):
                base_skills = [existing for existing in base_skills if existing.canonical_name != s.canonical_name] + [s]

        # 5. Education Extraction
        education = self._extract_education(sections.get("education", ""))

        # 6. Experience Extraction
        experience = self._extract_experience(sections.get("experience", ""))

        # 7. Projects Extraction
        projects = self._extract_projects(sections.get("projects", ""))

        # Collect evidence-backed skills from projects & experiences
        evidence_skills_dict = {}
        for exp in experience:
            exp_label = f"Experience: {exp.role or 'Role'}" + (f" at {exp.company}" if exp.company else "")
            exp_content = f"{exp.role or ''} {exp.company or ''} {' '.join(exp.responsibilities)}"
            for s in self.skill_extractor.extract_skills(exp_content, source_section=exp_label):
                evidence_skills_dict[s.canonical_name] = s

        for p in projects:
            proj_label = f"Project: {p.name}"
            proj_content = f"{p.name} {p.description or ''} {' '.join(p.bullet_points)}"
            for s in self.skill_extractor.extract_skills(proj_content, source_section=proj_label):
                evidence_skills_dict[s.canonical_name] = s

        # Global skill set prioritizing evidence-backed project/experience skills
        all_skills_dict = {s.canonical_name: s for s in base_skills}
        all_skills_dict.update(evidence_skills_dict)
        final_skills = sorted(list(all_skills_dict.values()), key=lambda s: s.canonical_name)
        categorized_skills = self.skill_extractor.categorize_skills(final_skills)

        # 8. Certifications Extraction
        certifications = self._extract_certifications(sections.get("certifications", ""))

        # 9. Achievements Extraction
        achievements = clean_bullets(sections.get("achievements", ""))

        # 10. Total Years of Experience Estimation
        total_years = self._estimate_total_experience(experience, text)

        return ResumeProfileResponse(
            filename=filename,
            contact=contact,
            summary=summary,
            skills=final_skills,
            categorized_skills=categorized_skills,
            education=education,
            experience=experience,
            projects=projects,
            certifications=certifications,
            achievements=achievements,
            total_years_experience=total_years,
            raw_sections=sections,
        )

    def _extract_contact(self, full_text: str, contact_section: str) -> ContactInfo:
        """Extract candidate contact details from header / top of document."""
        source_text = contact_section if contact_section else "\n".join(full_text.split("\n")[:10])

        email = extract_email(full_text)
        phone = extract_phone(full_text)
        linkedin, github, portfolio = extract_links(full_text)
        name = extract_candidate_name(source_text, email)

        # Location heuristic: look for City, State / Country patterns
        location = None
        loc_match = re.search(
            r"\b([A-Z][a-zA-Z\s]+,\s*(?:[A-Z]{2}|[A-Z][a-zA-Z\s]+|USA|United States|India|UK|Canada|Germany))\b",
            source_text,
        )
        if loc_match:
            loc_candidate = loc_match.group(1).strip()
            if len(loc_candidate.split(",")) == 2 and not any(w in loc_candidate.lower() for w in ["university", "college", "company"]):
                location = loc_candidate

        return ContactInfo(
            name=name,
            email=email,
            phone=phone,
            linkedin=linkedin,
            github=github,
            portfolio=portfolio,
            location=location,
        )

    def _extract_education(self, text: str) -> List[EducationItem]:
        """Parse structured education entries from education section."""
        if not text:
            return []

        items: List[EducationItem] = []
        blocks = [b.strip() for b in re.split(r"\n\s*\n", text) if b.strip()]

        for block in blocks:
            lines = [l.strip() for l in block.split("\n") if l.strip()]
            if not lines:
                continue

            degree_str = None
            institution_str = None
            field_str = None
            gpa_str = None

            # GPA detection
            gpa_match = re.search(r"\b(?:gpa|cgpa)[\s:]*([0-9]\.?[0-9]*(?:\s*/\s*[0-9]+(?:\.0)?)?)\b", block, re.IGNORECASE)
            if gpa_match:
                gpa_str = gpa_match.group(1).strip()

            # Date range detection
            start_date, end_date, _, _ = extract_date_range(block)

            # Degree & Major pattern
            degree_line_idx = -1
            for idx, line in enumerate(lines):
                deg_match = re.search(
                    r"\b(B\.?Tech|B\.?E\.?|B\.?S\.?c?|Bachelor(?:'s)?|M\.?S\.?c?|M\.?Tech|Master(?:'s)?|Ph\.?D|Doctorate|Associate(?:'s)?|Diploma)\b(?:\s+(?:of\s+science|of\s+technology|of\s+engineering|of\s+arts))?(?:\s+(?:in|of)\s+([A-Za-z\s&,]+))?",
                    line,
                    re.IGNORECASE,
                )
                if deg_match:
                    degree_str = standardize_degree(deg_match.group(1))
                    degree_line_idx = idx
                    if deg_match.group(2):
                        field_str = deg_match.group(2).strip()

                # Institution detection
                inst_match = re.search(
                    r"\b((?:[A-Za-z\s&,]+\s+)?(?:University|College|Institute|School|Academy|Polytechnic)(?:\s+(?:of\s+)?[A-Za-z\s&,]+)?)\b",
                    line,
                    re.IGNORECASE,
                )
                if inst_match and not institution_str:
                    institution_str = inst_match.group(1).strip()

            # If no institution found via keyword, use first line that isn't the degree line
            if not institution_str and len(lines) > 0:
                for idx, line in enumerate(lines):
                    if idx == degree_line_idx:
                        continue
                    if len(line.split()) <= 10 and not re.search(r"\b(20\d{2}|19\d{2}|gpa|cgpa)\b", line, re.IGNORECASE):
                        institution_str = line
                        break

            if degree_str or institution_str:
                items.append(
                    EducationItem(
                        degree=degree_str,
                        field_of_study=field_str,
                        institution=institution_str,
                        start_date=start_date,
                        end_date=end_date,
                        gpa=gpa_str,
                    )
                )

        return items

    def _extract_experience(self, text: str) -> List[ExperienceItem]:
        """Parse structured work experience history with robust header segmentation."""
        if not text or not text.strip():
            return []

        lines = [l.strip() for l in text.split("\n") if l.strip()]
        if not lines:
            return []

        action_verbs = {
            "implemented", "built", "engineered", "designed", "developed", "created",
            "collaborated", "architected", "applied", "evaluated", "aligned", "resolved",
            "maintained", "conducted", "led", "assisted", "performed", "analyzed",
            "integrated", "optimized", "automated", "coordinated", "delivered",
            "formulated", "generated", "managed", "organized", "provided", "researched",
            "tested", "utilized", "facilitated", "spearheaded", "authored", "executed",
            "handled", "trained", "configured", "refactored", "monitored", "deployed",
            "constructed", "spearhead", "pioneered", "boosted", "enhanced", "streamlined",
            "established", "reduced", "increased", "migrated", "scaled", "programmed",
        }

        title_pattern = re.compile(
            r"\b(Software\s+(?:Development\s+)?Intern|Software\s+Engineer|Developer|Frontend(?:\s+Developer)?|Backend(?:\s+Developer)?|Full\s+Stack(?:\s+Developer)?|Data\s+Scientist|ML\s+Engineer|DevOps|Architect|Manager|Lead|Intern|Analyst|Consultant|Administrator|Specialist|Associate|Researcher|Engineer|Director|Executive|Trainee|AI-ML|Web\s+Development)\b",
            re.IGNORECASE,
        )

        header_indices: List[int] = []

        def is_header_line(i: int) -> bool:
            line = lines[i]
            clean = re.sub(rf"^[{BULLET_CHARS}]+|^\d+[\.\)]\s*", "", line).strip()
            if not clean:
                return False

            # If previous line was a header without dates, and current line is the date/location metadata line, current line belongs to the previous header
            if i > 0 and (i - 1) in header_indices:
                prev_line = lines[i - 1]
                prev_has_date = bool(re.search(r"\b(20\d{2}|19\d{2})\b", prev_line))
                curr_has_date = bool(re.search(r"\b(20\d{2}|19\d{2})\b", clean))
                if not prev_has_date and curr_has_date:
                    return False

            first_word = clean.split()[0].lower().rstrip(":,;")
            has_date = bool(re.search(r"\b(20\d{2}|19\d{2}|present|current)\b", clean, re.IGNORECASE))
            has_header_sep = any(s in clean for s in [" | ", " — ", " – ", " - ", " at "])
            next_line = lines[i + 1] if i + 1 < len(lines) else ""
            next_is_bullet = bool(re.match(rf"^[{BULLET_CHARS}]", next_line))

            # If it starts with an action verb and has no date range, it's definitely a bullet/responsibility
            if first_word in action_verbs and not (has_date and has_header_sep):
                return False

            # If it starts with sub-bullet and no date, it's a bullet
            if re.match(r"^[◦▫\-\*\+–—>]\s+", line) and not has_date:
                return False

            has_title_kw = bool(title_pattern.search(clean))

            # Numbered experience entries (e.g. 1. Software Engineer)
            if re.match(r"^(?:\d+[\.\)]|\[\d+\])\s+[A-Za-z0-9]", line) and (has_title_kw or has_date):
                return True

            # Line with title keyword and (date or header separator or followed by bullet or multi-line header)
            if has_title_kw and (has_date or has_header_sep or next_is_bullet or (i + 1 < len(lines) and bool(re.search(r"\b(20\d{2}|19\d{2})\b", lines[i + 1])))):
                return True

            # If line has both date and header separator (e.g. "Google | Mountain View, CA | 2021 - 2023")
            if has_date and has_header_sep and len(clean.split()) <= 15:
                return True

            return False

        # Find header line indices sequentially
        for i in range(len(lines)):
            if is_header_line(i):
                header_indices.append(i)

        # If no header lines detected, fallback to single block starting at line 0
        if not header_indices:
            header_indices = [0]

        # Group lines into blocks
        blocks = []
        for idx in range(len(header_indices)):
            start_idx = header_indices[idx]
            end_idx = header_indices[idx + 1] if idx + 1 < len(header_indices) else len(lines)
            blocks.append(lines[start_idx:end_idx])

        items: List[ExperienceItem] = []
        for block_lines in blocks:
            if not block_lines:
                continue

            block_text = "\n".join(block_lines)
            start_date, end_date, is_current, duration_years = extract_date_range(block_text)
            techs = [s.canonical_name for s in self.skill_extractor.extract_skills(block_text)]

            # Determine where responsibilities/bullets start
            header_line_count = 1
            if len(block_lines) > 1:
                second_line = block_lines[1]
                # If second line is not a bullet and not starting with an action verb, it may be company/location/date
                if not re.match(rf"^[{BULLET_CHARS}]|^\d+[\.\)]\s*", second_line):
                    second_first_word = second_line.split()[0].lower().rstrip(":,;")
                    if second_first_word not in action_verbs and len(second_line.split()) <= 10:
                        header_line_count = 2

            header_lines = block_lines[:header_line_count]
            body_lines = block_lines[header_line_count:]

            # Parse role & company from header lines
            combined_header = " ".join(header_lines)
            # Remove date range text from combined header to avoid polluting company/role
            clean_hdr = combined_header
            if start_date and end_date:
                clean_hdr = re.sub(
                    r"(?:(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.?\s+)?(?:\d{4}|\d{1,2}/\d{4}|\d{1,2}/\d{2})\s*(?:–|-|—|to|until)\s*(?:(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.?\s+)?(?:\d{4}|\d{1,2}/\d{4}|\d{1,2}/\d{2}|present|current|now|ongoing)",
                    "",
                    clean_hdr,
                    flags=re.IGNORECASE,
                )
            clean_hdr = re.sub(rf"^[{BULLET_CHARS}]+|^\d+[\.\)]\s*", "", clean_hdr).strip()
            clean_hdr = re.sub(r"[\(\[\{]\s*[\)\]\}]", "", clean_hdr).strip()

            role = None
            company = None

            # Check for delimiters in header
            if " | " in clean_hdr:
                parts = clean_hdr.split(" | ")
                p0, p1 = parts[0].strip(), parts[1].strip()
                if title_pattern.search(p0):
                    role = p0
                    company = p1
                else:
                    company = p0
                    role = p1
            elif " at " in clean_hdr.lower():
                parts = re.split(r"\s+at\s+", clean_hdr, flags=re.IGNORECASE)
                role = parts[0].strip()
                company = parts[1].strip()
            elif any(sep in clean_hdr for sep in [" — ", " – ", " - "]):
                for sep in [" — ", " – ", " - "]:
                    if sep in clean_hdr:
                        parts = clean_hdr.split(sep, 1)
                        p0, p1 = parts[0].strip(), parts[1].strip()
                        if title_pattern.search(p0):
                            role = p0
                            company = p1
                        else:
                            company = p0
                            role = p1
                        break
            elif len(header_lines) == 2:
                # Multi-line header
                role = re.sub(rf"^[{BULLET_CHARS}]+|^\d+[\.\)]\s*", "", header_lines[0]).strip()
                company = re.sub(rf"^[{BULLET_CHARS}]+|^\d+[\.\)]\s*", "", header_lines[1]).strip()
            else:
                # Single line with no explicit separator
                title_match = re.search(
                    r"\b(Software\s+(?:Development\s+)?Intern|Software\s+Engineer|Developer|Frontend\s+Developer|Backend\s+Developer|Full\s+Stack\s+Developer|Data\s+Scientist|ML\s+Engineer|DevOps\s+Engineer|Product\s+Manager|Project\s+Manager|Intern|Analyst|Consultant|Architect)\b",
                    clean_hdr,
                    re.IGNORECASE,
                )
                if title_match:
                    role = title_match.group(0).strip()
                    remainder = clean_hdr[title_match.end():].strip()
                    remainder = re.sub(r"^(?:at\s+|@\s*|,?\s*)", "", remainder).strip()
                    company = remainder if remainder else None
                else:
                    role = clean_hdr

            # Clean company name of trailing locations, lingering separators, and common suffixes
            if company:
                company = re.sub(r"\s*\|\s*.*$", "", company).strip()
                company = re.sub(r"\s*,\s*(?:India|USA|United States|UK|Canada|Remote|Hybrid|On-site).*$", "", company, flags=re.IGNORECASE).strip()
                company = re.sub(r"(?:Remote|Hybrid|On-site)?\s*Internship", "", company, flags=re.IGNORECASE).strip()
                company = re.sub(r"\b(20\d{2}|19\d{2})\b.*$", "", company).strip()
                company = company.rstrip(" ,-–—|")

            # Responsibilities
            bullets = clean_bullets("\n".join(body_lines))
            duration_str = f"{duration_years} yrs" if duration_years else None

            items.append(
                ExperienceItem(
                    role=role,
                    company=company if company else None,
                    start_date=start_date,
                    end_date=end_date,
                    is_current=is_current,
                    duration=duration_str,
                    responsibilities=bullets,
                    technologies=techs,
                )
            )

        return items

    def _extract_projects(self, text: str) -> List[ProjectItem]:
        """
        Parse projects section into structured items supporting arbitrary numbers of projects (1, 2, 3, 5+).
        Hierarchy-aware segmentation:
        - Numbered projects: '1. FoodForU' / 'Project 1:'
        - Top-level bullet project headers (•, ▪, ■)
        - Standalone unbulleted titles followed by sub-bullets or delimiters/parentheses
        - Blank-line separated blocks
        """
        if not text or not text.strip():
            return []

        raw_blocks = [b.strip() for b in re.split(r"\n\s*\n", text) if b.strip()]
        if len(raw_blocks) > 1:
            blocks = raw_blocks
        else:
            lines = [l.strip() for l in text.split("\n") if l.strip()]
            if not lines:
                return []

            # 1. Numbered projects: '1. FoodForU', '2. Resume Match'
            numbered_indices = [
                i
                for i, l in enumerate(lines)
                if re.match(r"^(?:\d+[\.\)]|\[\d+\]|project\s+\d+[:\.\-]?)\s+[A-Za-z0-9]", l, re.IGNORECASE)
            ]
            if len(numbered_indices) >= 2 or (len(numbered_indices) == 1 and numbered_indices[0] == 0):
                boundaries = numbered_indices + [len(lines)]
                blocks = ["\n".join(lines[boundaries[k] : boundaries[k + 1]]) for k in range(len(boundaries) - 1)]
            else:
                # 2. Check if line 0 is an unbulleted title (e.g. 'CloudMonitor | Python, AWS, Docker')
                line0_is_unbulleted_title = (
                    not re.match(rf"^[{BULLET_CHARS}]|^\d+[\.\)]\s*", lines[0])
                    and any(s in lines[0] for s in [" | ", " — ", " – ", " - "])
                )

                top_bullet_headers = []
                if not line0_is_unbulleted_title:
                    for i, l in enumerate(lines):
                        if re.match(r"^[•▪■]\s*[A-Za-z0-9]", l):
                            top_bullet_headers.append(i)

                if len(top_bullet_headers) >= 1:
                    boundaries = top_bullet_headers + [len(lines)]
                    blocks = ["\n".join(lines[boundaries[k] : boundaries[k + 1]]) for k in range(len(boundaries) - 1)]
                else:
                    # 3. Check for standalone unbulleted title lines
                    standalone_headers = []
                    for i, l in enumerate(lines):
                        is_bullet = bool(re.match(rf"^[{BULLET_CHARS}]|^\d+[\.\)]\s*", l))
                        if not is_bullet:
                            has_sep = any(s in l for s in [" | ", " — ", " – ", " - "])
                            has_paren = bool(re.search(r"\([A-Za-z0-9\s,+#/.-]+\)", l))
                            next_is_bullet = i + 1 < len(lines) and bool(re.match(rf"^[{BULLET_CHARS}]|^\d+[\.\)]\s*", lines[i + 1]))
                            is_continuation = l[0].islower() or (
                                i > 0
                                and lines[i - 1].rstrip().endswith(
                                    (",", ";", "and", "or", "to", "of", "for", "in", "with", "by")
                                )
                            )
                            if not is_continuation and (has_sep or has_paren or next_is_bullet) and len(l.split()) <= 12:
                                if not re.match(
                                    r"^(?:tech\s+stack|technologies|tools|key\s+features|responsibilities|role)\s*:?$",
                                    l,
                                    re.IGNORECASE,
                                ):
                                    standalone_headers.append(i)

                    if standalone_headers:
                        boundaries = standalone_headers + [len(lines)]
                        blocks = ["\n".join(lines[boundaries[k] : boundaries[k + 1]]) for k in range(len(boundaries) - 1)]
                    else:
                        blocks = raw_blocks

        items: List[ProjectItem] = []

        for block in blocks:
            block_lines = [l.strip() for l in block.split("\n") if l.strip()]
            if not block_lines:
                continue

            raw_header = block_lines[0]
            header_cleaned = re.sub(
                r"^(?:\d+[\.\)]|\[\d+\]|project\s+\d+[:\.\-]?|[•▪■◦▫\-\*\+–—>]+)\s*",
                "",
                raw_header,
            ).strip()

            # Check if line 1 (second line) is a subtitle / tech-stack line (not a sub-bullet)
            subtitle = None
            bullet_start_idx = 1
            if len(block_lines) > 1 and not re.match(rf"^[{BULLET_CHARS}]|^\d+[\.\)]\s*", block_lines[1]):
                subtitle = block_lines[1].strip()
                bullet_start_idx = 2

            name = header_cleaned
            tagline = None

            for sep in [" | ", " — ", " – ", " - "]:
                if sep in header_cleaned:
                    parts = header_cleaned.split(sep, 1)
                    name = parts[0].strip()
                    tagline = parts[1].strip()
                    break

            paren_match = re.match(r"^([^()]+)\s*\(([^()]+)\)", name)
            if paren_match:
                name = paren_match.group(1).strip()
                if not tagline:
                    tagline = paren_match.group(2).strip()

            if subtitle:
                if tagline:
                    desc = f"{tagline} {subtitle}".strip()
                else:
                    desc = subtitle
            else:
                desc = tagline or None

            # Extract unwrapped bullets from body lines only (excluding header line and subtitle)
            bullet_text = "\n".join(block_lines[bullet_start_idx:])
            bullets = clean_bullets(bullet_text)
            techs = [s.canonical_name for s in self.skill_extractor.extract_skills(block)]
            _, github_link, portfolio_link = extract_links(block)

            items.append(
                ProjectItem(
                    name=name,
                    description=desc,
                    bullet_points=bullets,
                    technologies=techs,
                    link=github_link or portfolio_link,
                )
            )

        return items

    def _extract_certifications(self, text: str) -> List[CertificationItem]:
        """Parse certifications section."""
        if not text:
            return []

        items: List[CertificationItem] = []
        lines = [l.strip() for l in text.split("\n") if l.strip()]

        for line in lines:
            cleaned = re.sub(r"^[\s•\-*+–—>]+|^\d+[\.\)]\s*", "", line).strip()
            if len(cleaned) < 3:
                continue

            # Check for year
            year_match = re.search(r"\b(20\d{2}|19\d{2})\b", cleaned)
            year = year_match.group(1) if year_match else None

            # Check for issuer e.g. "AWS Certified Solutions Architect (Amazon Web Services)"
            issuer = None
            for iss in ["AWS", "Amazon", "Microsoft", "Google", "Coursera", "Udemy", "Oracle", "Cisco", "Kubernetes"]:
                if iss.lower() in cleaned.lower():
                    issuer = iss
                    break

            items.append(CertificationItem(name=cleaned, issuer=issuer, issue_date=year))

        return items

    def _estimate_total_experience(self, experience: List[ExperienceItem], full_text: str) -> Optional[float]:
        """
        Calculates total years of experience from parsed positions or explicit text mentions.
        """
        # 1. Check for explicit text mention e.g. "5+ years of experience"
        explicit_match = re.search(r"(\d+(?:\.\d+)?)\+?\s*(?:years|yrs)(?:\s+of)?\s+experience", full_text, re.IGNORECASE)
        if explicit_match:
            try:
                return float(explicit_match.group(1))
            except ValueError:
                pass

        # 2. Sum up durations from parsed positions
        total = 0.0
        for exp in experience:
            if exp.duration:
                m = re.search(r"(\d+(?:\.\d+)?)", exp.duration)
                if m:
                    try:
                        total += float(m.group(1))
                    except ValueError:
                        pass

        return round(total, 1) if total > 0 else None


_resume_extractor = None


def get_resume_extractor() -> ResumeExtractor:
    """Singleton getter for ResumeExtractor."""
    global _resume_extractor
    if _resume_extractor is None:
        _resume_extractor = ResumeExtractor()
    return _resume_extractor
