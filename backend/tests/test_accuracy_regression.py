"""Comprehensive regression test suite for Phase 3 + Phase 4 Accuracy & Multi-Project Extraction."""

import pytest
from app.services.information_extraction.resume_extractor import get_resume_extractor
from app.services.information_extraction.job_extractor import get_job_extractor
from app.services.matching.matcher import match_resume_to_job
from app.schemas.matching import RecommendationType


USER_RESUME_TEXT = """Alex Sample
alex@example.com — +91-9000000001
linkedin.com/in/alex-sample — github.com/alex-sample

Education
• Example University, India
Aug 2023 – May 2027
◦ Relevant Coursework: Data Structures and Algorithms, Database Management Systems, Operating Systems, Algorithm
Design, Mathematics

Experience
• Software Development Intern ExampleSoft
Remote Internship May 2024 – July 2024
◦ Developed responsive frontend components for a career guidance platform using React.js, focusing on modern UI design
and user experience, while ensuring commitment to high-quality deliverables.
◦ Integrated frontend with RESTful APIs for dynamic data fetching and real-time updates, optimizing query performance
for faster response times and seamless user interactions.
◦ Implemented state management solutions using Redux to maintain application scalability and performance, applying fault
tolerance principles during development.
◦ Collaborated in an Agile environment, contributing to sprint planning, UI/UX discussions, code reviews, and daily standups,
demonstrating teamwork and competent project management.

Projects
• FoodForU - Real-Time Food Delivery App MERN Stack
◦ Designed and developed a full-stack food delivery platform using React.js, Node.js, Express.js, and MongoDB,
showcasing innovative technology in user interface design.
◦ Implemented real-time cart updates and dynamic UI with state management and API integration, optimizing the
experience through object-oriented design.
◦ Built scalable REST APIs and optimized backend performance to handle multiple concurrent users, applying principles of
distributed storage and system scalability.
• Resume Match Maker - Job Description Matching Tool NLP & Data Visualization
◦ Developed an NLP-based tool that analyzes resumes and job descriptions for similarity scoring and keyword analysis,
employing advanced techniques in text indexation and syntax analysis.
◦ Applied tokenization, cosine similarity, and TF-IDF for precise textual analysis while ensuring clear articulation of
results for end-users.
◦ Visualized results to help users improve resumes for better job matching accuracy, demonstrating a strong grasp of relational
database principles and data representation.
• Diabetes Prediction - ML Model for Healthcare Machine Learning
◦ Built a machine learning model in Python using scikit-learn to predict diabetes based on patient attributes, showcasing
skills in data science and statistical modeling.
◦ Performed data preprocessing, feature engineering, and applied algorithms like Logistic Regression and SVM, utilizing
additional skills in C++ for performance-critical components where needed.
◦ Created a simple UI to display predictions and model insights, reflecting a commitment to user-centric design and usability.

Technical Skills
• Programming Languages: C, Python, Java, HTML, CSS, JavaScript
• Frameworks/Technologies: MERN Stack (MongoDB, Express.js, React.js, Node.js)
• Databases: MySQL, Oracle SQL, MongoDB
• Tools & OS: Git, Linux, Windows

Certifications
• Python for Data Science – NPTEL
• Introduction to Cybersecurity – CISCO

Soft Skills
• Problem Solving, Communication, Teamwork, Time Management
Bachelor of Technology inComputerScience (AI); CGPA: 8/10
"""

USER_JD_TEXT = """Role Responsibilities

Data Collection:
Gather numbers and facts from internal databases or outside sources.

Data Cleaning:
Remove errors, fix broken code, and filter out bad information to ensure high accuracy.

Analysis:
Look for hidden patterns, trends, and key performance indicators.

Reporting:
Build clear charts, tables, and dashboards to share findings with team leaders.

Required Skills

Technical Tools:
Strong command of Microsoft Excel, SQL, and data visualization software like Tableau or Power BI.
Some roles also need basic Python or R.

Math and Logic:
Good grasp of basic statistics and problem-solving.

Communication:
Ability to explain technical charts and trends in simple terms for non-technical managers.

Qualifications

Education:
A bachelor's degree in math, computer science, statistics, economics, or a related field
(or equivalent work experience).

Experience:
Past hands-on experience managing and reporting on datasets.
"""


class TestAccuracyRegression:
    """Test suite ensuring multi-project extraction, alternative group handling, and matching realism."""

    def test_multi_project_resume_extraction(self):
        """Test A: Verifies all 3 projects are extracted with correct names and technologies."""
        extractor = get_resume_extractor()
        profile = extractor.extract_profile(USER_RESUME_TEXT)

        assert len(profile.projects) == 3, f"Expected 3 projects, found {len(profile.projects)}"

        proj_names = [p.name for p in profile.projects]
        assert "FoodForU" in proj_names
        assert "Resume Match Maker" in proj_names
        assert "Diabetes Prediction" in proj_names

        # Verify project skills are extracted
        food_proj = next(p for p in profile.projects if p.name == "FoodForU")
        assert any(t in food_proj.technologies for t in ["React", "Node.js", "Express.js", "MongoDB", "MERN Stack"])
        assert len(food_proj.bullet_points) == 3, f"Expected 3 bullets for FoodForU, got {len(food_proj.bullet_points)}"
        assert any("full-stack food delivery platform" in b for b in food_proj.bullet_points)
        assert any("real-time cart updates" in b for b in food_proj.bullet_points)
        assert any("scalable REST APIs" in b for b in food_proj.bullet_points)

        match_proj = next(p for p in profile.projects if p.name == "Resume Match Maker")
        assert any(t in match_proj.technologies for t in ["Natural Language Processing", "TF-IDF", "Cosine Similarity", "Data Visualization"])
        # Verify TensorFlow is NOT falsely detected ("TF" in TF-IDF must not trigger TensorFlow)
        assert "TensorFlow" not in match_proj.technologies, f"TensorFlow should NOT appear in Resume Match Maker technologies: {match_proj.technologies}"
        assert len(match_proj.bullet_points) == 3, f"Expected 3 bullets for Resume Match Maker, got {len(match_proj.bullet_points)}"
        assert any("NLP-based tool" in b for b in match_proj.bullet_points)
        assert any("tokenization, cosine similarity, and TF-IDF" in b for b in match_proj.bullet_points)
        assert any("Visualized results" in b for b in match_proj.bullet_points)

        diabetes_proj = next(p for p in profile.projects if p.name == "Diabetes Prediction")
        assert any(t in diabetes_proj.technologies for t in ["Python", "Scikit-Learn", "Feature Engineering", "Logistic Regression", "Support Vector Machines", "C++"])
        # Verify standalone C is NOT falsely detected (only C++ is mentioned)
        assert "C" not in diabetes_proj.technologies, f"Standalone C should NOT appear in Diabetes Prediction technologies: {diabetes_proj.technologies}"
        assert len(diabetes_proj.bullet_points) == 3, f"Expected 3 bullets for Diabetes Prediction, got {len(diabetes_proj.bullet_points)}"
        assert any("predict diabetes based on patient attributes" in b for b in diabetes_proj.bullet_points)
        assert any("data preprocessing, feature engineering" in b for b in diabetes_proj.bullet_points)
        assert any("Created a simple UI" in b for b in diabetes_proj.bullet_points)

        # Verify experience is extracted with unwrapped responsibilities
        assert len(profile.experience) == 1
        exp = profile.experience[0]
        assert "Software Development Intern" in exp.role
        assert len(exp.responsibilities) == 4, f"Expected 4 responsibilities, got {len(exp.responsibilities)}"
        assert any("responsive frontend components" in r for r in exp.responsibilities)
        assert any("RESTful APIs" in r for r in exp.responsibilities)
        assert any("Redux" in r for r in exp.responsibilities)
        assert any("Agile environment" in r for r in exp.responsibilities)

        # Verify project skills are merged into global resume skills with evidence provenance
        global_skills_map = {s.canonical_name: s for s in profile.skills}
        assert "Scikit-Learn" in global_skills_map
        assert "TF-IDF" in global_skills_map
        assert "Express.js" in global_skills_map

        # Verify evidence provenance is populated
        assert global_skills_map["Scikit-Learn"].source_section == "Project: Diabetes Prediction"
        assert global_skills_map["Scikit-Learn"].evidence_snippet is not None
        assert global_skills_map["TF-IDF"].source_section == "Project: Resume Match Maker"
        assert global_skills_map["Express.js"].source_section == "Project: FoodForU"

        # Verify false positives and inferred conflations are absent from global resume skills
        assert "TensorFlow" not in global_skills_map, "TensorFlow should NOT be in global skills"
        assert "Data Cleaning" not in global_skills_map, "Data Cleaning should NOT be extracted when resume only states data preprocessing"
        assert "Statistics" not in global_skills_map, "Statistics should NOT be extracted when resume only states statistical modeling"

        # Verify explicit skills are extracted accurately
        assert "Data Preprocessing" in global_skills_map
        assert global_skills_map["Data Preprocessing"].match_type == "explicit"
        assert "Statistical Modeling" in global_skills_map
        assert global_skills_map["Statistical Modeling"].match_type == "explicit"
        assert global_skills_map["TF-IDF"].match_type == "explicit"
        assert global_skills_map["Scikit-Learn"].match_type == "explicit"

    def test_job_description_skill_and_group_extraction(self):
        """Test B: Verifies JD extractor discovers all required skills and alternative groups."""
        extractor = get_job_extractor()
        profile = extractor.extract_profile(USER_JD_TEXT)

        all_extracted_skills = {s.canonical_name for s in profile.required_skills + profile.preferred_skills}

        # Check required tools & analytics skills
        assert "Microsoft Excel" in all_extracted_skills
        assert "SQL" in all_extracted_skills
        assert "Tableau" in all_extracted_skills
        assert "Power BI" in all_extracted_skills
        assert "Statistics" in all_extracted_skills
        assert "Data Cleaning" in all_extracted_skills
        assert "Data Visualization" in all_extracted_skills
        assert "Reporting" in all_extracted_skills

        # Check soft skills
        assert "Communication" in profile.soft_skills
        assert "Problem Solving" in profile.soft_skills

        # Check alternative groups
        alt_group_names = [g.name for g in profile.alternative_skill_groups]
        assert any("Tableau" in name and "Power BI" in name for name in alt_group_names)
        assert any("Python" in name and "R" in name for name in alt_group_names)

    def test_alternative_or_requirement_handling(self):
        """Test C: Verifies candidate with Python is not penalized for missing R in 'Python or R'."""
        resume_extractor = get_resume_extractor()
        job_extractor = get_job_extractor()

        res_profile = resume_extractor.extract_profile(USER_RESUME_TEXT)
        job_profile = job_extractor.extract_profile(USER_JD_TEXT)

        match_res = match_resume_to_job(res_profile, job_profile, USER_RESUME_TEXT, USER_JD_TEXT)

        # Check alternative group evaluation
        python_r_group = next(
            (g for g in match_res.skill_analysis.alternative_group_matches if "Python" in g.group_name and "R" in g.group_name),
            None
        )
        assert python_r_group is not None
        assert python_r_group.satisfied is True
        assert "Python" in python_r_group.matched_skills

        # Ensure R is not in missing required skills
        missing_req_names = [s.canonical_name for s in match_res.skill_analysis.missing_required_skills]
        assert "R" not in missing_req_names

        # Ensure no critical recommendation demanding R
        critical_recs = [r for r in match_res.recommendations if r.type == RecommendationType.CRITICAL]
        assert not any("Address Missing Required Skills: R" in r.title for r in critical_recs)

    def test_preferred_vs_required_classification(self):
        """Test D: Verifies 'Some roles also need basic Python or R' is classified as preferred."""
        job_extractor = get_job_extractor()
        profile = job_extractor.extract_profile(USER_JD_TEXT)

        python_or_r_group = next(
            (g for g in profile.alternative_skill_groups if "Python" in g.name and "R" in g.name),
            None
        )
        assert python_or_r_group is not None
        assert python_or_r_group.is_required is False

    def test_end_to_end_matching_realism(self):
        """Test E: Verifies full hybrid matching engine output on user test case."""
        resume_extractor = get_resume_extractor()
        job_extractor = get_job_extractor()

        res_profile = resume_extractor.extract_profile(USER_RESUME_TEXT)
        job_profile = job_extractor.extract_profile(USER_JD_TEXT)

        match_res = match_resume_to_job(res_profile, job_profile, USER_RESUME_TEXT, USER_JD_TEXT)

        # Matched required should contain Data Visualization (explicitly possessed).
        # Data Cleaning and Statistics are NOT explicit matches since resume contains Data Preprocessing and Statistical Modeling.
        matched_req = {s.canonical_name for s in match_res.skill_analysis.matched_required_skills}
        assert "Data Visualization" in matched_req
        assert "Data Cleaning" not in matched_req, "Data Cleaning should NOT be in matched_req"
        assert "Statistics" not in matched_req, "Statistics should NOT be in matched_req"

        # Missing required contains Data Cleaning, Statistics, Excel, Reporting, SQL (unless exact match)
        missing_req = {s.canonical_name for s in match_res.skill_analysis.missing_required_skills}
        assert "Data Cleaning" in missing_req
        assert "Statistics" in missing_req
        assert "Microsoft Excel" in missing_req
        assert "Reporting" in missing_req

        # Partial matches should recognize related semantic concepts
        partial_req_skills = {p.required_skill for p in match_res.skill_analysis.partial_matches}
        assert "Data Cleaning" in partial_req_skills, "Data Cleaning should have partial match via Data Preprocessing"
        assert "Statistics" in partial_req_skills, "Statistics should have partial match via Statistical Modeling"
        assert "SQL" in partial_req_skills, "SQL should have partial match via MySQL/Oracle Database"

        # Alternative group for Tableau / Power BI should be flagged as unsatisfied
        tableau_bi_group = next(
            (g for g in match_res.skill_analysis.alternative_group_matches if "Tableau" in g.group_name and "Power BI" in g.group_name),
            None
        )
        assert tableau_bi_group is not None
        assert tableau_bi_group.satisfied is False

        # Explainability bullet points exist
        assert len(match_res.why_this_score) >= 4

        # Recommendations contain choice requirement recommendation for Tableau or Power BI
        assert any("Power BI or Tableau" in r.title or "Tableau or Power BI" in r.title for r in match_res.recommendations)

    def test_arbitrary_project_formats_generalization(self):
        """Test F: Verifies generalization across multiple arbitrary project header styles."""
        extractor = get_resume_extractor()

        # Format 1: Pipe delimited
        pipe_resume = """John Doe
Projects
E-Commerce Platform | React, Node.js | 2024
Built online storefront handling orders.
Autonomous Drone Tracker | Python, OpenCV | 2023
Developed object tracking algorithms.
Smart Home Hub | Go, MQTT | 2022
Engineered IoT device protocol.
"""
        prof1 = extractor.extract_profile(pipe_resume)
        assert len(prof1.projects) == 3
        assert prof1.projects[0].name == "E-Commerce Platform"
        assert prof1.projects[1].name == "Autonomous Drone Tracker"
        assert prof1.projects[2].name == "Smart Home Hub"

        # Format 2: Parentheses tech stack
        paren_resume = """Jane Doe
Projects
Cloud Backup Engine (Go, AWS S3)
Automated snapshot lifecycle management.
Realtime Chat Service (TypeScript, WebSockets)
Supports 10k concurrent chat connections.
"""
        prof2 = extractor.extract_profile(paren_resume)
        assert len(prof2.projects) == 2
        assert prof2.projects[0].name == "Cloud Backup Engine"
        assert prof2.projects[1].name == "Realtime Chat Service"

    def test_experience_action_verb_bullet_regression(self):
        """Test G: Verifies action-verb bullet points are not parsed as fake experience items."""
        sample_resume = """Priya Sample
Pune, India | +91-9000000002 | priya@example.com | github.com/priya-sample

SUMMARY
B.Tech CS student with two industry internships in AI/ML and web development.

EDUCATION
Example University, India
Bachelor of Technology — Computer Science 2023 – 2027

TECHNICAL SKILLS
Languages: Python, C, JavaScript, HTML5, CSS3 Frameworks: Bootstrap, REST APIs

WORK EXPERIENCE
AI-ML Virtual Intern | BrightLearn Jul 2024 – Sep 2024
• Implemented end-to-end ML pipelines in Python — covering data cleaning, feature engineering, model training, and evaluation — gaining practical exposure to the complete machine learning workflow.
• Applied preprocessing techniques (missing value handling, encoding, normalization) to prepare datasets for predictive modelling tasks, improving data quality and model readiness.
• Evaluated model performance using accuracy, precision, and recall metrics to compare algorithms and communicate data-driven insights clearly.
Web Development Intern | Northwind Academy Pvt Ltd Jul 2024 – Sep 2024
• Built responsive web applications using HTML5, CSS3, JavaScript, and Bootstrap, ensuring cross-browser compatibility and mobile-first layouts across all deliverables.
• Engineered dynamic UI components and interactive features that improved page usability; resolved 10+ frontend bugs using browser DevTools, enhancing site stability.
• Aligned UI implementations with design specs through team collaboration, delivering consistent, polished interfaces on schedule.

PROJECTS
API-Based Student Activity Tracking System | HTML, CSS, JavaScript
• Architected a zero-setup, browser-based Skill Tracking System for engineering colleges.
"""
        extractor = get_resume_extractor()
        profile = extractor.extract_profile(sample_resume)

        # Must extract exactly 2 experience entries, NOT 3
        assert len(profile.experience) == 2, f"Expected 2 experience items, got {len(profile.experience)}"

        exp1 = profile.experience[0]
        assert exp1.role == "AI-ML Virtual Intern", f"Expected 'AI-ML Virtual Intern', got '{exp1.role}'"
        assert exp1.company == "BrightLearn", f"Expected 'BrightLearn', got '{exp1.company}'"
        assert len(exp1.responsibilities) == 3

        exp2 = profile.experience[1]
        assert exp2.role == "Web Development Intern", f"Expected 'Web Development Intern', got '{exp2.role}'"
        assert exp2.company == "Northwind Academy Pvt Ltd", f"Expected 'Northwind Academy Pvt Ltd', got '{exp2.company}'"
        assert len(exp2.responsibilities) == 3

        # Verify that the 'Engineered dynamic UI components...' line is correctly stored as responsibility bullet 2
        assert any("Engineered dynamic UI components" in r for r in exp2.responsibilities)
        assert any("resolved 10+ frontend bugs" in r for r in exp2.responsibilities)

