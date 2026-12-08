"""Structured skill matching engine with canonical normalization, partial matches, and alternative OR groups."""

from typing import Dict, List, Set
from app.schemas.matching import (
    AlternativeGroupMatchResult,
    PartialSkillMatch,
    SkillMatchResult,
)
from app.schemas.profile import JobProfileResponse, ResumeProfileResponse, SkillItem
from app.services.matching.models import SKILL_RELATIONSHIPS


class SkillMatcher:
    """Evaluates skill alignment between candidate resume and job requirements."""

    def match_skills(
        self,
        resume: ResumeProfileResponse,
        job: JobProfileResponse,
    ) -> SkillMatchResult:
        """
        Calculates exact, preferred, partial, and alternative group skill matches.
        """
        # Map of canonical candidate skills
        candidate_skills: Dict[str, SkillItem] = {s.canonical_name: s for s in resume.skills}
        candidate_canonical_set: Set[str] = set(candidate_skills.keys())

        # 1. Evaluate Alternative Skill Groups (e.g. 'Tableau or Power BI', 'Python or R')
        alt_group_results: List[AlternativeGroupMatchResult] = []
        skills_in_alt_groups: Set[str] = set()

        for alt_group in job.alternative_skill_groups:
            matched_in_group: List[str] = []
            missing_in_group: List[str] = []
            matched_evidence: Dict[str, str] = {}

            for sk in alt_group.skills:
                skills_in_alt_groups.add(sk.canonical_name)
                canonical = sk.canonical_name
                # Check exact or partial
                if canonical in candidate_canonical_set:
                    matched_in_group.append(canonical)
                    cand_item = candidate_skills[canonical]
                    ev = cand_item.evidence_snippet or cand_item.name
                    matched_evidence[canonical] = f"{cand_item.source_section or 'Resume'}: {ev}"
                else:
                    # Check partial subsumption
                    subsumed_cand = None
                    for cand in candidate_canonical_set:
                        if cand in SKILL_RELATIONSHIPS and canonical in SKILL_RELATIONSHIPS[cand]:
                            subsumed_cand = cand
                            break

                    if subsumed_cand:
                        matched_in_group.append(canonical)
                        cand_item = candidate_skills[subsumed_cand]
                        rel = SKILL_RELATIONSHIPS[subsumed_cand][canonical]
                        matched_evidence[canonical] = f"{subsumed_cand} ({rel}) via {cand_item.source_section or 'Resume'}"
                    else:
                        missing_in_group.append(canonical)

            satisfied = len(matched_in_group) > 0
            alt_group_results.append(
                AlternativeGroupMatchResult(
                    group_name=alt_group.name,
                    satisfied=satisfied,
                    is_required=alt_group.is_required,
                    matched_skills=matched_in_group,
                    missing_skills=missing_in_group,
                    matched_evidence=matched_evidence,
                )
            )

        # 2. Match Standalone Required Skills (excluding those handled by alternative groups)
        matched_required: List[SkillItem] = []
        missing_required: List[SkillItem] = []
        partial_matches: List[PartialSkillMatch] = []

        for req_skill in job.required_skills:
            canonical = req_skill.canonical_name

            # If skill belongs to an alternative group, it is evaluated via the group result
            if canonical in skills_in_alt_groups:
                if canonical in candidate_canonical_set:
                    if not any(m.canonical_name == canonical for m in matched_required):
                        matched_required.append(candidate_skills[canonical])
                continue

            if canonical in candidate_canonical_set:
                matched_required.append(candidate_skills[canonical])
            else:
                # Check for partial / related matches
                partial_found = False
                for cand_skill_name in candidate_canonical_set:
                    if cand_skill_name in SKILL_RELATIONSHIPS and canonical in SKILL_RELATIONSHIPS[cand_skill_name]:
                        cand_item = candidate_skills[cand_skill_name]
                        partial_matches.append(
                            PartialSkillMatch(
                                candidate_skill=cand_skill_name,
                                required_skill=canonical,
                                relationship=SKILL_RELATIONSHIPS[cand_skill_name][canonical],
                                candidate_evidence=cand_item.evidence_snippet or f"Found in {cand_item.source_section or 'resume'}",
                            )
                        )
                        partial_found = True
                        break

                missing_required.append(req_skill)

        # 3. Match Preferred Skills
        matched_preferred: List[SkillItem] = []
        missing_preferred: List[SkillItem] = []

        for pref_skill in job.preferred_skills:
            canonical = pref_skill.canonical_name

            # If in an alternative group that is already satisfied by another skill, do not flag as missing
            if canonical in skills_in_alt_groups:
                # Check if group is satisfied
                matching_groups = [g for g in alt_group_results if canonical in (g.matched_skills + g.missing_skills)]
                if canonical in candidate_canonical_set:
                    if not any(m.canonical_name == canonical for m in matched_preferred):
                        matched_preferred.append(candidate_skills[canonical])
                elif any(g.satisfied for g in matching_groups):
                    # Group is satisfied by alternative, so do not add to missing_preferred
                    continue
                else:
                    missing_preferred.append(pref_skill)
                continue

            if canonical in candidate_canonical_set:
                matched_preferred.append(candidate_skills[canonical])
            else:
                missing_preferred.append(pref_skill)

        # 4. Match Soft Skills
        matched_soft: List[str] = []
        candidate_soft_set = set(resume.categorized_skills.soft_skills)
        for soft_skill in job.soft_skills:
            if soft_skill in candidate_soft_set:
                matched_soft.append(soft_skill)

        # 5. Calculate Requirement Units & Coverage Score
        # Total required units = standalone required + required alternative groups
        req_alt_groups = [g for g in alt_group_results if g.is_required]
        satisfied_req_alt = [g for g in req_alt_groups if g.satisfied]

        standalone_req_total = len([s for s in job.required_skills if s.canonical_name not in skills_in_alt_groups])
        total_req_units = standalone_req_total + len(req_alt_groups)

        # Matched standalone required + satisfied required alt groups + partial credits
        standalone_matched = len([s for s in matched_required if s.canonical_name not in skills_in_alt_groups])
        effective_matched_units = standalone_matched + len(satisfied_req_alt) + (0.5 * len(partial_matches))

        # Preferred units
        pref_alt_groups = [g for g in alt_group_results if not g.is_required]
        satisfied_pref_alt = [g for g in pref_alt_groups if g.satisfied]
        standalone_pref_total = len([s for s in job.preferred_skills if s.canonical_name not in skills_in_alt_groups])
        total_pref_units = standalone_pref_total + len(pref_alt_groups)

        if total_req_units == 0:
            if total_pref_units > 0:
                req_cov_pct = 100.0
                pref_matched = len(matched_preferred) + len(satisfied_pref_alt)
                pref_cov_pct = round((pref_matched / max(1, total_pref_units)) * 100.0, 1)
                skill_score = pref_cov_pct
            else:
                req_cov_pct = 100.0
                pref_cov_pct = 100.0
                skill_score = 100.0
        else:
            req_cov_pct = round(min(100.0, (effective_matched_units / total_req_units) * 100.0), 1)

            if total_pref_units > 0:
                pref_matched = len([s for s in matched_preferred if s.canonical_name not in skills_in_alt_groups]) + len(satisfied_pref_alt)
                pref_cov_pct = round((pref_matched / max(1, total_pref_units)) * 100.0, 1)
                skill_score = min(100.0, round(0.80 * req_cov_pct + 0.20 * pref_cov_pct, 1))
            else:
                pref_cov_pct = 100.0
                skill_score = min(100.0, req_cov_pct)

        # Soft skill bonus (up to +5% capped at 100)
        if len(matched_soft) > 0:
            skill_score = min(100.0, round(skill_score + min(5.0, len(matched_soft) * 1.5), 1))

        return SkillMatchResult(
            score=max(0.0, min(100.0, skill_score)),
            matched_required_skills=matched_required,
            missing_required_skills=missing_required,
            matched_preferred_skills=matched_preferred,
            missing_preferred_skills=missing_preferred,
            matched_soft_skills=matched_soft,
            partial_matches=partial_matches,
            alternative_group_matches=alt_group_results,
            required_coverage_pct=req_cov_pct,
            preferred_coverage_pct=pref_cov_pct,
        )


_skill_matcher = None


def get_skill_matcher() -> SkillMatcher:
    """Singleton getter for SkillMatcher."""
    global _skill_matcher
    if _skill_matcher is None:
        _skill_matcher = SkillMatcher()
    return _skill_matcher
