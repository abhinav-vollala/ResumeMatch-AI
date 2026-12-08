"""Skill extraction and normalization engine using curated taxonomy and regex matching."""

import re
from typing import Dict, List, Optional, Set, Tuple
from app.schemas.profile import CategorizedSkills, SkillItem
from app.services.information_extraction.models import SkillCategory
from app.services.information_extraction.skill_database import (
    SKILL_DEFINITIONS,
    SkillDefinition,
    get_skill_lookup,
)


class SkillExtractor:
    """Extracts, canonicalizes, and categorizes skills from text."""

    def __init__(self):
        self.skill_lookup = get_skill_lookup()
        self._compiled_patterns: List[Tuple[SkillDefinition, re.Pattern, str, str]] = []
        self._compile_patterns()

    def _compile_patterns(self):
        """Compile regex patterns for high-precision boundary matching.

        All terms across all skills are sorted by length descending *globally*
        so that longer compound terms (e.g. 'TF-IDF', 'C++') always match
        before shorter ambiguous substrings (e.g. 'TF', 'C').
        Each compiled entry also tracks whether the term is 'explicit' (alias) or 'inferred' (related_term).
        """
        # Collect (skill_def, term, match_type) triples, then sort globally by term length desc
        all_terms: List[Tuple[SkillDefinition, str, str]] = []
        for skill_def in SKILL_DEFINITIONS:
            # Canonical name counts as explicit
            all_terms.append((skill_def, skill_def.canonical_name, "explicit"))
            for alias in skill_def.aliases:
                all_terms.append((skill_def, alias, "explicit"))

        # Global sort: longest terms first so compound terms match before short ambiguous substrings
        all_terms.sort(key=lambda t: len(t[1]), reverse=True)

        for skill_def, term, match_type in all_terms:
            term_clean = term.strip()
            if not term_clean:
                continue

            # Escape special chars
            escaped = re.escape(term_clean)

            # Special treatment for short/symbolic terms like C, R
            # These single-letter language names require strict isolation:
            # - Not preceded by any letter/digit (lookbehind)
            # - Not followed by any letter/digit, +, #, or /letter (lookahead)
            # This prevents matching C in "Created", R in "Resume", C in "C++", etc.
            if term_clean.upper() in ["C", "R"]:
                pattern_str = rf"(?<![A-Za-z0-9]){re.escape(term_clean)}(?![A-Za-z0-9\+\#/])(?:\s+(?:programming|language|developer))?"
                pattern = re.compile(pattern_str, 0 if skill_def.is_exact_case else re.IGNORECASE)
            elif term_clean in ["C++", "C#", ".NET"]:
                # Boundary on start, space/punct boundary on end
                pattern_str = rf"(?:^|[\s,;/|({{[\[]){re.escape(term_clean)}(?:$|[\s,;/|)}}:.!?\]])"
                pattern = re.compile(pattern_str, re.IGNORECASE)
            else:
                # Standard word boundary
                pattern_str = rf"\b{escaped}\b"
                flags = 0 if skill_def.is_exact_case else re.IGNORECASE
                pattern = re.compile(pattern_str, flags)

            self._compiled_patterns.append((skill_def, pattern, term_clean, match_type))

    def extract_skills(self, text: str, source_section: Optional[str] = None) -> List[SkillItem]:
        """
        Extract unique normalized skills from text with evidence provenance.

        Returns a list of SkillItem with canonical names, categories, source section, evidence snippet,
        and match_type ('explicit' for direct alias matches, 'inferred' for semantic/related-concept matches).
        """
        if not text or not text.strip():
            return []

        matched_canonicals: Set[str] = set()
        # Track which character ranges are already claimed by a matched term.
        # This prevents a short alias (e.g. 'C') from matching within text already
        # consumed by a longer term (e.g. 'C++').
        claimed_spans: List[Tuple[int, int]] = []
        extracted: List[SkillItem] = []

        for skill_def, pattern, term, match_type in self._compiled_patterns:
            if skill_def.canonical_name in matched_canonicals:
                continue

            match = pattern.search(text)
            if match:
                # Check if this match overlaps with any already-claimed span
                match_start, match_end = match.start(), match.end()
                if any(not (match_end <= cs or match_start >= ce) for cs, ce in claimed_spans):
                    continue

                matched_canonicals.add(skill_def.canonical_name)
                claimed_spans.append((match_start, match_end))
                # Use the matched string as original detected name
                detected_name = match.group(1) if match.groups() else match.group(0).strip()
                evidence = self._find_evidence_snippet(text, match.start(), match.end())
                extracted.append(
                    SkillItem(
                        name=detected_name,
                        canonical_name=skill_def.canonical_name,
                        category=skill_def.category.value,
                        source_section=source_section,
                        evidence_snippet=evidence,
                        match_type=match_type,
                    )
                )

        # Sort alphabetically by canonical name for deterministic output
        extracted.sort(key=lambda s: s.canonical_name)
        return extracted

    def _find_evidence_snippet(self, text: str, start_char: int, end_char: int) -> str:
        """Find the surrounding line or sentence providing concrete evidence for a matched skill."""
        line_start = text.rfind("\n", 0, start_char)
        line_start = 0 if line_start == -1 else line_start + 1

        line_end = text.find("\n", end_char)
        line_end = len(text) if line_end == -1 else line_end

        snippet = text[line_start:line_end].strip()
        # Clean leading bullet symbols
        snippet = re.sub(r"^[\s•\-*+–—>]+\s*", "", snippet)
        if len(snippet) > 220:
            s = max(0, start_char - 70)
            e = min(len(text), end_char + 70)
            snippet = f"...{text[s:e].strip()}..."
        return snippet

    def categorize_skills(self, skills: List[SkillItem]) -> CategorizedSkills:
        """Group a list of SkillItem into categorized buckets."""
        categorized = CategorizedSkills()

        for skill in skills:
            cat = skill.category
            name = skill.canonical_name

            if cat == SkillCategory.PROGRAMMING_LANGUAGE.value:
                categorized.programming_languages.append(name)
            elif cat == SkillCategory.FRAMEWORK.value:
                categorized.frameworks_and_libraries.append(name)
            elif cat == SkillCategory.DATABASE.value:
                categorized.databases.append(name)
            elif cat == SkillCategory.CLOUD_DEVOPS.value:
                categorized.cloud_and_devops.append(name)
            elif cat == SkillCategory.AI_ML.value:
                categorized.ai_and_ml.append(name)
            elif cat == SkillCategory.DEVELOPER_TOOLS.value:
                categorized.developer_tools.append(name)
            elif cat == SkillCategory.SOFT_SKILL.value:
                categorized.soft_skills.append(name)
            else:
                categorized.other.append(name)

        # Ensure all lists are sorted and deduplicated
        categorized.programming_languages = sorted(list(set(categorized.programming_languages)))
        categorized.frameworks_and_libraries = sorted(list(set(categorized.frameworks_and_libraries)))
        categorized.databases = sorted(list(set(categorized.databases)))
        categorized.cloud_and_devops = sorted(list(set(categorized.cloud_and_devops)))
        categorized.ai_and_ml = sorted(list(set(categorized.ai_and_ml)))
        categorized.developer_tools = sorted(list(set(categorized.developer_tools)))
        categorized.soft_skills = sorted(list(set(categorized.soft_skills)))
        categorized.other = sorted(list(set(categorized.other)))

        return categorized

    def classify_job_skills(
        self,
        full_text: str,
        required_text: str = "",
        preferred_text: str = "",
    ) -> Tuple[List[SkillItem], List[SkillItem], List[str]]:
        """
        Classifies skills into required technical, preferred technical, and soft skills for a job description.
        """
        all_skills = self.extract_skills(full_text)

        required_skills: List[SkillItem] = []
        preferred_skills: List[SkillItem] = []
        soft_skills: List[str] = []

        # If explicit section text is provided, extract directly
        req_extracted = {s.canonical_name for s in self.extract_skills(required_text)} if required_text else set()
        pref_extracted = {s.canonical_name for s in self.extract_skills(preferred_text)} if preferred_text else set()

        for skill in all_skills:
            if skill.category == SkillCategory.SOFT_SKILL.value:
                soft_skills.append(skill.canonical_name)
                continue

            if skill.canonical_name in pref_extracted and skill.canonical_name not in req_extracted:
                preferred_skills.append(skill)
            elif skill.canonical_name in req_extracted and skill.canonical_name not in pref_extracted:
                required_skills.append(skill)
            else:
                # Bi-directional context matching
                skill_term = re.escape(skill.canonical_name)
                pref_pattern = rf"(?:(?:preferred|plus|bonus|nice\s+to\s+have|ideal|desired|advantageous|optional|good\s+to\s+have|some\s+roles(?:\s+also)?\s+need)[^.\n]*?\b{skill_term}\b|\b{skill_term}\b[^.\n]*?(?:is\s+(?:a\s+)?(?:plus|bonus|preferred|optional|desired|advantageous|nice\s+to\s+have)))"
                if re.search(pref_pattern, full_text, re.IGNORECASE):
                    preferred_skills.append(skill)
                else:
                    required_skills.append(skill)

        # Deduplicate soft skills
        soft_skills = sorted(list(set(soft_skills)))

        return required_skills, preferred_skills, soft_skills


# Global extractor instance
_skill_extractor = None


def get_skill_extractor() -> SkillExtractor:
    """Singleton getter for SkillExtractor."""
    global _skill_extractor
    if _skill_extractor is None:
        _skill_extractor = SkillExtractor()
    return _skill_extractor
