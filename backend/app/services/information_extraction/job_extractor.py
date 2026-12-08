"""Job Description information extraction engine producing structured JobProfileResponse."""

import re
from typing import List, Optional, Tuple
from app.schemas.profile import (
    EducationRequirement,
    ExperienceRequirement,
    JobProfileResponse,
    SkillAlternativeGroup,
    SkillItem,
)
from app.services.information_extraction.models import SeniorityLevel
from app.services.information_extraction.normalizer import clean_bullets, standardize_degree
from app.services.information_extraction.section_parser import get_section_parser
from app.services.information_extraction.skill_extractor import get_skill_extractor


class JobExtractor:
    """Orchestrates structured requirements extraction from Job Description text."""

    def __init__(self):
        self.section_parser = get_section_parser()
        self.skill_extractor = get_skill_extractor()

    def extract_profile(self, text: str, filename: Optional[str] = "text_input") -> JobProfileResponse:
        """
        Main pipeline: takes clean job description text and produces structured JobProfileResponse.
        """
        if not text or not text.strip():
            return JobProfileResponse(filename=filename)

        # 1. Section Segmentation
        sections = self.section_parser.parse_sections(text)

        # 2. Title & Company Detection
        title, company = self._extract_title_and_company(text, sections)

        # 3. Summary / Overview
        summary = sections.get("summary")
        if not summary:
            # Fallback: first 3 lines before requirements
            first_lines = [l.strip() for l in text.split("\n")[:4] if l.strip()]
            summary = " ".join(first_lines) if first_lines else None

        # 4. Extract Alternative Skill Choice Groups ('OR' clauses)
        all_skills = self.skill_extractor.extract_skills(text)
        alternative_groups = self._extract_alternative_skill_groups(text, all_skills)

        # 5. Required vs Preferred Skills & Soft Skills
        req_text = sections.get("requirements", "")
        pref_text = sections.get("preferred", "")
        required_skills, preferred_skills, soft_skills = self.skill_extractor.classify_job_skills(
            full_text=text,
            required_text=req_text,
            preferred_text=pref_text,
        )

        # Reconcile with alternative groups: if a skill is in an optional/preferred alternative group, ensure it's in preferred_skills
        pref_alt_skill_names = set()
        for alt_group in alternative_groups:
            if not alt_group.is_required:
                for s in alt_group.skills:
                    pref_alt_skill_names.add(s.canonical_name)

        if pref_alt_skill_names:
            reclassified_req = []
            for s in required_skills:
                if s.canonical_name in pref_alt_skill_names:
                    if not any(p.canonical_name == s.canonical_name for p in preferred_skills):
                        preferred_skills.append(s)
                else:
                    reclassified_req.append(s)
            required_skills = reclassified_req

        # 6. Experience Requirements
        experience_req = self._extract_experience_requirement(text)

        # 7. Education Requirements
        education_req = self._extract_education_requirement(text)

        # 8. Responsibilities & Qualifications
        responsibilities = clean_bullets(sections.get("responsibilities", ""))
        required_qualifications = clean_bullets(req_text)
        preferred_qualifications = clean_bullets(pref_text)

        # 9. Tools & Technologies (flat list of canonical names)
        all_tech = [s.canonical_name for s in required_skills + preferred_skills]

        # 10. Important domain keywords
        keywords = self._extract_keywords(text)

        return JobProfileResponse(
            filename=filename,
            title=title,
            company=company,
            summary=summary,
            required_skills=required_skills,
            preferred_skills=preferred_skills,
            alternative_skill_groups=alternative_groups,
            soft_skills=soft_skills,
            experience_requirements=experience_req,
            education_requirements=education_req,
            responsibilities=responsibilities,
            required_qualifications=required_qualifications,
            preferred_qualifications=preferred_qualifications,
            tools_and_technologies=sorted(list(set(all_tech))),
            keywords=keywords,
            raw_sections=sections,
        )

    def _extract_alternative_skill_groups(self, text: str, all_skills: List[SkillItem]) -> List[SkillAlternativeGroup]:
        """Detects alternative 'OR' or '/' linked skill choices in text."""
        groups: List[SkillAlternativeGroup] = []
        lines_and_sentences = re.split(r"[\n.!?]+", text)

        for segment in lines_and_sentences:
            seg = segment.strip()
            if not seg or not re.search(r"\b(?:or|/)\b", seg, re.IGNORECASE):
                continue

            seg_skills = self.skill_extractor.extract_skills(seg)
            if len(seg_skills) < 2:
                continue

            for i in range(len(seg_skills)):
                for j in range(i + 1, len(seg_skills)):
                    s1 = seg_skills[i]
                    s2 = seg_skills[j]

                    p1 = re.escape(s1.name.lower())
                    p2 = re.escape(s2.name.lower())
                    c1 = re.escape(s1.canonical_name.lower())
                    c2 = re.escape(s2.canonical_name.lower())

                    or_pattern = rf"(?:{p1}|{c1})\s*(?:,|\s+)?\s+(?:or|/)\s+(?:{p2}|{c2})"
                    rev_pattern = rf"(?:{p2}|{c2})\s*(?:,|\s+)?\s+(?:or|/)\s+(?:{p1}|{c1})"

                    if re.search(or_pattern, seg.lower()) or re.search(rev_pattern, seg.lower()):
                        is_pref = bool(
                            re.search(
                                r"\b(?:preferred|plus|bonus|nice\s+to\s+have|ideal|desired|advantageous|some\s+roles|optional|may\s+need|good\s+to\s+have)\b",
                                seg,
                                re.IGNORECASE,
                            )
                        )
                        group_name = f"{s1.canonical_name} or {s2.canonical_name}"
                        if not any(g.name == group_name for g in groups):
                            groups.append(
                                SkillAlternativeGroup(
                                    name=group_name,
                                    skills=[s1, s2],
                                    is_required=not is_pref,
                                    raw_text=seg,
                                )
                            )
        return groups

    def _extract_title_and_company(self, text: str, sections: dict) -> Tuple[Optional[str], Optional[str]]:
        """Extract job designation and company name."""
        lines = [l.strip() for l in text.split("\n") if l.strip()]
        title = None
        company = None

        # Explicit regex: "Job Title: Senior Backend Engineer" or "Position: ..."
        # Guard against 'Role Responsibilities' or 'Role Overview'
        title_match = re.search(r"(?:job\s+title|position\s+title|position|job\s+role)[\s:]+([^\n,]+)", text, re.IGNORECASE)
        if title_match:
            cand = title_match.group(1).strip()
            if not any(w in cand.lower() for w in ["responsibilit", "overview", "description", "requirement"]):
                title = cand

        company_match = re.search(r"(?:company|organization|employer)[\s:]+([^\n,]+)", text, re.IGNORECASE)
        if company_match:
            company = company_match.group(1).strip()

        # Heuristic from top line: "Senior Software Engineer at Google"
        if not title and lines:
            first_line = lines[0]
            if " at " in first_line.lower():
                parts = re.split(r"\s+at\s+", first_line, flags=re.IGNORECASE)
                title = parts[0].strip()
                company = parts[1].strip()
            elif (
                len(first_line.split()) <= 6
                and not any(
                    w in first_line.lower()
                    for w in ["about", "requirements", "description", "responsibilit", "qualifications", "overview"]
                )
            ):
                title = first_line

        return title, company

    def _extract_experience_requirement(self, text: str) -> Optional[ExperienceRequirement]:
        """Extract minimum years of experience and seniority level."""
        min_years = None
        max_years = None
        raw_mention = None

        range_match = re.search(
            r"(\d+(?:\.\d+)?)\s*(?:-|to|–)\s*(\d+(?:\.\d+)?)\s*\+?\s*(?:years|yrs)(?:\s+of)?(?:\s+[a-zA-Z\s]{0,35})?\s+experience",
            text,
            re.IGNORECASE,
        )
        if range_match:
            try:
                min_years = float(range_match.group(1))
                max_years = float(range_match.group(2))
                raw_mention = range_match.group(0)
            except ValueError:
                pass
        else:
            single_match = re.search(
                r"(?:at\s+least|minimum\s+of)?\s*(\d+(?:\.\d+)?)\s*\+?\s*(?:years|yrs)(?:\s+of)?(?:\s+[a-zA-Z\s]{0,35})?\s+experience",
                text,
                re.IGNORECASE,
            )
            if single_match:
                try:
                    min_years = float(single_match.group(1))
                    raw_mention = single_match.group(0)
                except ValueError:
                    pass

        if min_years is None:
            # Requirements that never say "experience", e.g. "8 years of kitchen management"
            plain_match = re.search(
                r"(?:(?:at\s+least|minimum(?:\s+of)?)\s+(\d+(?:\.\d+)?)\s*\+?\s*(?:years|yrs)\b"
                r"|(?<!for )(?<!over )\b(\d+(?:\.\d+)?)\s*\+?\s*(?:years|yrs)\s+(?:of|in)\s+(?!age\b)[a-z])",
                text,
                re.IGNORECASE,
            )
            if plain_match:
                min_years = float(plain_match.group(1) or plain_match.group(2))
                raw_mention = plain_match.group(0)

        # Seniority level inference
        level = None
        if min_years is not None:
            if min_years >= 7:
                level = SeniorityLevel.LEAD.value
            elif min_years >= 4:
                level = SeniorityLevel.SENIOR.value
            elif min_years >= 2:
                level = SeniorityLevel.MID.value
            else:
                level = SeniorityLevel.ENTRY.value
        elif re.search(r"\b(?:lead|principal|staff|architect)\b", text, re.IGNORECASE):
            level = SeniorityLevel.LEAD.value
        elif re.search(r"\bsenior\b", text, re.IGNORECASE):
            level = SeniorityLevel.SENIOR.value
        elif re.search(r"\b(?:junior|entry[\s-]level|intern|fresh graduate)\b", text, re.IGNORECASE):
            level = SeniorityLevel.ENTRY.value

        if min_years is not None or level is not None:
            return ExperienceRequirement(
                min_years=min_years,
                max_years=max_years,
                level=level,
                raw_mention=raw_mention,
            )

        return None

    def _extract_education_requirement(self, text: str) -> Optional[EducationRequirement]:
        """Extract degree requirements and acceptable fields of study."""
        degree_level = None
        fields = []
        raw_mention = None

        deg_match = re.search(
            r"\b(B\.?Tech|B\.?E\.?|B\.?S\.?|Bachelor(?:'s)?|M\.?S\.?|M\.?Tech|Master(?:'s)?|Ph\.?D|Doctorate)\b(?:\s+(?:degree\s+)?(?:in|of)\s+([A-Za-z\s&,]+(?:Science|Engineering|Technology|Math|Statistics|Economics|related\s+field)))?",
            text,
            re.IGNORECASE,
        )

        if deg_match:
            degree_level = standardize_degree(deg_match.group(1))
            raw_mention = deg_match.group(0)
            if deg_match.group(2):
                raw_fields = deg_match.group(2).strip()
                fields = [f.strip() for f in re.split(r",|\s+or\s+|\s+and\s+", raw_fields) if len(f.strip()) > 3]

        if degree_level:
            return EducationRequirement(
                degree_level=degree_level,
                fields=fields,
                raw_mention=raw_mention,
            )

        return None

    def _extract_keywords(self, text: str) -> List[str]:
        """Extract key technical and industry domain keywords from the job description."""
        domain_patterns = [
            r"\b(?:microservices|distributed\s+systems|cloud-native|high\s+availability|scalability|restful\s+apis|ci/cd|agile|scrum|test-driven\s+development|system\s+architecture|security|etl|data\s+pipeline|data\s+collection|data\s+cleaning|data\s+analysis|reporting|dashboards?|data\s+visualization|kpis?|key\s+performance\s+indicators|statistics|patterns|trends|spreadsheets?|problem[\s-]solving|communication)\b"
        ]

        keywords: Set[str] = set()
        for p in domain_patterns:
            for match in re.finditer(p, text, re.IGNORECASE):
                keywords.add(match.group(0).lower())

        return sorted(list(keywords))


_job_extractor = None


def get_job_extractor() -> JobExtractor:
    """Singleton getter for JobExtractor."""
    global _job_extractor
    if _job_extractor is None:
        _job_extractor = JobExtractor()
    return _job_extractor
