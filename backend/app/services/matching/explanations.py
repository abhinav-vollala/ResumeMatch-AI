"""Explainability engine and evidence-based recommendation generator."""

from typing import List
from app.schemas.matching import (
    EducationMatchResult,
    ExperienceMatchResult,
    KeywordMatchResult,
    MatchLevel,
    RecommendationItem,
    RecommendationType,
    ScoreBreakdown,
    SkillMatchResult,
)
from app.schemas.profile import JobProfileResponse, ResumeProfileResponse


class ExplanationEngine:
    """Generates human-interpretable justifications and actionable recommendations."""

    def generate_why_this_score(
        self,
        overall_score: float,
        match_level: MatchLevel,
        breakdown: ScoreBreakdown,
        skills: SkillMatchResult,
        experience: ExperienceMatchResult,
        education: EducationMatchResult,
        keywords: KeywordMatchResult,
        job: JobProfileResponse,
    ) -> List[str]:
        """Creates narrative bullet points explaining why the candidate received this score."""
        explanations: List[str] = []

        # 1. Overall summary
        explanations.append(
            f"Overall compatibility is rated as {match_level.value} ({overall_score:.1f}/100) based on multi-signal evaluation across skills, semantic context, experience, education, and domain terminology."
        )

        # 2. Skill match explanation
        total_req = len(skills.matched_required_skills) + len(skills.missing_required_skills)
        if total_req > 0:
            matched_req_count = len(skills.matched_required_skills)
            explanations.append(
                f"Required Skills ({breakdown.skills_score:.0f}%): Matched {matched_req_count} of {total_req} required technical skills ({skills.required_coverage_pct:.0f}% coverage)."
            )
        elif not (job.required_skills or job.preferred_skills or job.alternative_skill_groups):
            explanations.append(
                f"Skills ({breakdown.skills_score:.0f}%): No technical skills were recognised in this job description, "
                "so the skill score is based on how similar the two texts are."
            )
        if skills.alternative_group_matches:
            for ag in skills.alternative_group_matches:
                if ag.satisfied:
                    explanations.append(f"Alternative Requirement: Satisfied '{ag.group_name}' via {', '.join(ag.matched_skills)}.")
        if skills.partial_matches:
            relations = [f"{p.candidate_skill} → {p.required_skill}" for p in skills.partial_matches[:2]]
            explanations.append(f"Partial/Related Skills: Detected related experience ({', '.join(relations)}).")

        # 3. Semantic & TF-IDF alignment
        explanations.append(
            f"Content & Lexical Alignment: Achieved {breakdown.semantic_score:.0f}% semantic similarity on responsibilities and {breakdown.tfidf_score:.0f}% classical lexical alignment."
        )

        # 4. Experience explanation
        explanations.append(f"Experience ({breakdown.experience_score:.0f}%): {experience.explanation}")

        # 5. Education explanation
        explanations.append(f"Education ({breakdown.education_score:.0f}%): {education.explanation}")

        return explanations

    def generate_recommendations(
        self,
        skills: SkillMatchResult,
        experience: ExperienceMatchResult,
        education: EducationMatchResult,
        keywords: KeywordMatchResult,
        resume: ResumeProfileResponse,
        job: JobProfileResponse,
    ) -> List[RecommendationItem]:
        """Generates evidence-based, deterministic recommendations."""
        recs: List[RecommendationItem] = []

        # 1. Critical Recommendations: Missing Standalone Required Skills
        if skills.missing_required_skills:
            missing_names = [s.canonical_name for s in skills.missing_required_skills[:4]]
            recs.append(
                RecommendationItem(
                    type=RecommendationType.CRITICAL,
                    title=f"Address Missing Required Skills: {', '.join(missing_names)}",
                    description=(
                        f"The job description explicitly requires: {', '.join(missing_names)}. "
                        "If you have genuine academic or industry experience with these technologies, "
                        "ensure they are prominently highlighted in your skills and project descriptions."
                    ),
                )
            )

        # 2. Unsatisfied Alternative Required Groups (e.g. 'Tableau or Power BI')
        for ag in skills.alternative_group_matches:
            if ag.is_required and not ag.satisfied:
                recs.append(
                    RecommendationItem(
                        type=RecommendationType.CRITICAL,
                        title=f"Address Choice Requirement: {ag.group_name}",
                        description=(
                            f"The position requires experience with either {', '.join(ag.missing_skills)}. "
                            f"If you have experience with any of these tools (e.g. {ag.missing_skills[0]}), "
                            "add it to your resume to satisfy this requirement."
                        ),
                    )
                )

        # 3. Improvement Recommendations: Missing Preferred Skills
        if skills.missing_preferred_skills:
            pref_names = [s.canonical_name for s in skills.missing_preferred_skills[:3]]
            recs.append(
                RecommendationItem(
                    type=RecommendationType.IMPROVEMENT,
                    title=f"Consider Adding Preferred Skills: {', '.join(pref_names)}",
                    description=(
                        f"Adding experience with preferred skills like {', '.join(pref_names)} "
                        "can give your application a competitive advantage over other candidates."
                    ),
                )
            )

        # 4. Domain Keyword Alignment
        if keywords.missing_keywords and len(keywords.missing_keywords) > 0:
            top_missing_kw = keywords.missing_keywords[:4]
            recs.append(
                RecommendationItem(
                    type=RecommendationType.IMPROVEMENT,
                    title="Incorporate Domain Keywords",
                    description=(
                        f"Key industry terminology such as '{', '.join(top_missing_kw)}' was found in the job description "
                        "but not in your resume. Incorporating these terms naturally into your bullet points improves ATS and reviewer alignment."
                    ),
                )
            )

        # 5. Strengths
        if skills.matched_required_skills:
            top_matched = [s.canonical_name for s in skills.matched_required_skills[:4]]
            recs.append(
                RecommendationItem(
                    type=RecommendationType.STRENGTH,
                    title="Strong Core Competencies",
                    description=(
                        f"Your verified experience in {', '.join(top_matched)} directly aligns with the primary requirements of this position."
                    ),
                )
            )

        if not (job.required_skills or job.preferred_skills or job.alternative_skill_groups):
            recs.append(
                RecommendationItem(
                    type=RecommendationType.IMPROVEMENT,
                    title="No Technical Skills Found In This Job",
                    description=(
                        "No skills from the supported list appear in this job description. "
                        "Check that the full text was pasted. Roles outside tech may not be scored well."
                    ),
                )
            )

        return recs


_explanation_engine = None


def get_explanation_engine() -> ExplanationEngine:
    """Singleton getter for ExplanationEngine."""
    global _explanation_engine
    if _explanation_engine is None:
        _explanation_engine = ExplanationEngine()
    return _explanation_engine
