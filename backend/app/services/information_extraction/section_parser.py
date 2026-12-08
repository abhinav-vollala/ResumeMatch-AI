"""Resume and Job Description section detection and boundary segmentation."""

import re
from typing import Dict, List, NamedTuple, Optional, Tuple
from app.services.information_extraction.models import SectionType


class SectionMatch(NamedTuple):
    section_type: SectionType
    raw_heading: str
    start_pos: int
    end_pos: int


# Comprehensive regex patterns matching 40+ heading variations
SECTION_HEADER_PATTERNS: List[Tuple[SectionType, re.Pattern]] = [
    # Contact (often top lines, but sometimes explicitly labeled)
    (
        SectionType.CONTACT,
        re.compile(
            r"^(?:contact(?:\s+information|\s+details)?|personal\s+details|personal\s+info)\s*:?$",
            re.IGNORECASE,
        ),
    ),
    # Summary / Objective
    (
        SectionType.SUMMARY,
        re.compile(
            r"^(?:professional\s+summary|summary\s+of\s+qualifications|executive\s+summary|career\s+summary|summary|profile|about\s+me|career\s+objective|objective)\s*:?$",
            re.IGNORECASE,
        ),
    ),
    # Skills
    (
        SectionType.SKILLS,
        re.compile(
            r"^(?:technical\s+skills|core\s+competencies|key\s+skills|skills\s+&(?:amp;)?\s+technologies|technologies|tech\s+stack|programming\s+skills|tools\s+&(?:amp;)?\s+technologies|skills\s+and\s+abilities|skills)\s*:?$",
            re.IGNORECASE,
        ),
    ),
    # Experience
    (
        SectionType.EXPERIENCE,
        re.compile(
            r"^(?:work\s+experience|professional\s+experience|professional\s+background|employment\s+history|work\s+history|experience|relevant\s+experience|career\s+history|internships?|industry\s+experience)\s*:?$",
            re.IGNORECASE,
        ),
    ),
    # Education
    (
        SectionType.EDUCATION,
        re.compile(
            r"^(?:education\s+&(?:amp;)?\s+qualifications|academic\s+background|educational\s+background|academic\s+history|education|academics|degrees)\s*:?$",
            re.IGNORECASE,
        ),
    ),
    # Projects
    (
        SectionType.PROJECTS,
        re.compile(
            r"^(?:personal\s+projects|academic\s+projects|key\s+projects|technical\s+projects|selected\s+projects|projects\s+portfolio|projects)\s*:?$",
            re.IGNORECASE,
        ),
    ),
    # Certifications
    (
        SectionType.CERTIFICATIONS,
        re.compile(
            r"^(?:certifications?\s+&(?:amp;)?\s+licenses|licenses?\s+&(?:amp;)?\s+certifications?|professional\s+certifications?|certificates?|certifications?)\s*:?$",
            re.IGNORECASE,
        ),
    ),
    # Achievements / Awards
    (
        SectionType.ACHIEVEMENTS,
        re.compile(
            r"^(?:honors\s+&(?:amp;)?\s+awards|awards\s+&(?:amp;)?\s+achievements|key\s+achievements|achievements|accomplishments|awards|honors)\s*:?$",
            re.IGNORECASE,
        ),
    ),
    # Publications
    (
        SectionType.PUBLICATIONS,
        re.compile(
            r"^(?:publications\s+&(?:amp;)?\s+papers|research\s+publications|publications|papers|patents)\s*:?$",
            re.IGNORECASE,
        ),
    ),
    # Job Description: Requirements / Qualifications
    (
        SectionType.REQUIREMENTS,
        re.compile(
            r"^(?:minimum\s+qualifications|basic\s+qualifications|required\s+qualifications|required\s+skills|must\s+have|requirements|what\s+you['’]ll\s+need|what\s+we['’]re\s+looking\s+for|qualifications|who\s+you\s+are)\s*:?$",
            re.IGNORECASE,
        ),
    ),
    # Job Description: Preferred / Nice to have
    (
        SectionType.PREFERRED,
        re.compile(
            r"^(?:preferred\s+qualifications|preferred\s+skills|bonus\s+points|nice\s+to\s+have|plus\s+points|desired\s+qualifications|desired\s+skills|additional\s+qualifications)\s*:?$",
            re.IGNORECASE,
        ),
    ),
    # Job Description: Responsibilities
    (
        SectionType.RESPONSIBILITIES,
        re.compile(
            r"^(?:key\s+responsibilities|core\s+responsibilities|primary\s+responsibilities|role\s+responsibilities|roles?\s+&(?:amp;)?\s+responsibilities|roles?\s+and\s+responsibilities|what\s+you['’]ll\s+do|duties\s+&(?:amp;)?\s+responsibilities|job\s+responsibilities|responsibilities|the\s+role)\s*:?$",
            re.IGNORECASE,
        ),
    ),
]


class SectionParser:
    """Detects and segments text into logical sections."""

    def parse_sections(self, text: str) -> Dict[str, str]:
        """
        Segment text into a dictionary mapping section name -> text content.
        """
        if not text or not text.strip():
            return {}

        lines = text.split("\n")
        headings: List[Tuple[int, SectionType, str]] = []  # (line_index, section_type, line_text)

        for idx, line in enumerate(lines):
            line_str = line.strip()
            # Fast filters: headings are typically 1-6 words, < 60 chars, not starting with bullet symbols
            if not line_str or len(line_str) > 60 or line_str.startswith(("-", "•", "*", "+", "–", "—", ">")):
                continue

            # Strip markdown formatting like ## or **
            cleaned_heading = re.sub(r"^[#*_\-–—\s]+|[#*_\-–—\s]+$", "", line_str).strip()

            for sec_type, pattern in SECTION_HEADER_PATTERNS:
                if pattern.match(cleaned_heading):
                    headings.append((idx, sec_type, line_str))
                    break

        if not headings:
            # If no explicit headings detected, return entire text under misc
            return {"body": text.strip()}

        sections: Dict[str, str] = {}

        # Content before first heading is typically Contact / Intro
        first_line_idx = headings[0][0]
        if first_line_idx > 0:
            header_intro = "\n".join(lines[:first_line_idx]).strip()
            if header_intro:
                sections["contact"] = header_intro

        # Slice between identified heading lines
        for i in range(len(headings)):
            curr_idx, curr_type, curr_name = headings[i]
            next_idx = headings[i + 1][0] if (i + 1 < len(headings)) else len(lines)

            section_body = "\n".join(lines[curr_idx + 1 : next_idx]).strip()
            sec_key = curr_type.value

            # If section key already exists (e.g. multiple project sections), append
            if sec_key in sections:
                sections[sec_key] = f"{sections[sec_key]}\n\n{section_body}".strip()
            else:
                sections[sec_key] = section_body

        return sections


_section_parser = None


def get_section_parser() -> SectionParser:
    """Singleton getter for SectionParser."""
    global _section_parser
    if _section_parser is None:
        _section_parser = SectionParser()
    return _section_parser
