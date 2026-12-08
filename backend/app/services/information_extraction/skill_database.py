"""Comprehensive taxonomy of technical and soft skills with canonical mapping and aliases."""

from typing import Dict, List, NamedTuple
from app.services.information_extraction.models import SkillCategory


class SkillDefinition(NamedTuple):
    """Definition of a skill with canonical name, category, and recognized aliases.

    - aliases: Direct synonyms, naming variations, and abbreviations that are exact equivalents (match_type='explicit').
    """

    canonical_name: str
    category: SkillCategory
    aliases: List[str]
    is_exact_case: bool = False  # If True, casing must match (for short tokens like 'C', 'R', 'Go')


# Extensive taxonomy of 300+ skills categorized for precise matching and normalization
SKILL_DEFINITIONS: List[SkillDefinition] = [
    # -------------------------------------------------------------
    # Programming Languages
    # -------------------------------------------------------------
    SkillDefinition("Python", SkillCategory.PROGRAMMING_LANGUAGE, ["python", "python3", "python 3", "py"]),
    SkillDefinition("JavaScript", SkillCategory.PROGRAMMING_LANGUAGE, ["javascript", "js", "ecmascript", "es6", "es2015", "es2020"]),
    SkillDefinition("TypeScript", SkillCategory.PROGRAMMING_LANGUAGE, ["typescript", "ts"]),
    SkillDefinition("Java", SkillCategory.PROGRAMMING_LANGUAGE, ["java", "core java", "j2ee", "java 8", "java 11", "java 17"]),
    SkillDefinition("C++", SkillCategory.PROGRAMMING_LANGUAGE, ["c++", "cpp", "c / c++"]),
    SkillDefinition("C#", SkillCategory.PROGRAMMING_LANGUAGE, ["c#", "csharp", "c-sharp"]),
    SkillDefinition("C", SkillCategory.PROGRAMMING_LANGUAGE, ["c language", "ansi c"], is_exact_case=True),
    SkillDefinition("Go", SkillCategory.PROGRAMMING_LANGUAGE, ["golang", "go language", "go lang"]),
    SkillDefinition("Rust", SkillCategory.PROGRAMMING_LANGUAGE, ["rust", "rustlang"]),
    SkillDefinition("Ruby", SkillCategory.PROGRAMMING_LANGUAGE, ["ruby", "ruby on rails"]),
    SkillDefinition("PHP", SkillCategory.PROGRAMMING_LANGUAGE, ["php", "php7", "php8"]),
    SkillDefinition("Swift", SkillCategory.PROGRAMMING_LANGUAGE, ["swift", "swiftui"]),
    SkillDefinition("Kotlin", SkillCategory.PROGRAMMING_LANGUAGE, ["kotlin"]),
    SkillDefinition("Scala", SkillCategory.PROGRAMMING_LANGUAGE, ["scala"]),
    SkillDefinition("R", SkillCategory.PROGRAMMING_LANGUAGE, ["r", "r language", "r programming", "r-project", "r/rstudio"], is_exact_case=True),
    SkillDefinition("SQL", SkillCategory.PROGRAMMING_LANGUAGE, ["sql", "structured query language", "t-sql", "pl/sql", "plsql"]),
    SkillDefinition("HTML", SkillCategory.PROGRAMMING_LANGUAGE, ["html", "html5"]),
    SkillDefinition("CSS", SkillCategory.PROGRAMMING_LANGUAGE, ["css", "css3"]),
    SkillDefinition("Sass", SkillCategory.PROGRAMMING_LANGUAGE, ["sass", "scss"]),
    SkillDefinition("Bash", SkillCategory.PROGRAMMING_LANGUAGE, ["bash", "shell script", "shell scripting", "sh", "zsh"]),
    SkillDefinition("PowerShell", SkillCategory.PROGRAMMING_LANGUAGE, ["powershell", "posh"]),
    SkillDefinition("Dart", SkillCategory.PROGRAMMING_LANGUAGE, ["dart"]),
    SkillDefinition("Lua", SkillCategory.PROGRAMMING_LANGUAGE, ["lua"]),
    SkillDefinition("Perl", SkillCategory.PROGRAMMING_LANGUAGE, ["perl"]),
    SkillDefinition("MATLAB", SkillCategory.PROGRAMMING_LANGUAGE, ["matlab"]),
    SkillDefinition("Solidity", SkillCategory.PROGRAMMING_LANGUAGE, ["solidity", "smart contracts"]),

    # -------------------------------------------------------------
    # Frameworks & Libraries
    # -------------------------------------------------------------
    SkillDefinition("React", SkillCategory.FRAMEWORK, ["react", "reactjs", "react.js", "react native"]),
    SkillDefinition("Next.js", SkillCategory.FRAMEWORK, ["next.js", "nextjs", "next js", "next 13", "next 14", "next 15"]),
    SkillDefinition("Vue.js", SkillCategory.FRAMEWORK, ["vue", "vuejs", "vue.js", "vue 3", "nuxt", "nuxtjs"]),
    SkillDefinition("Angular", SkillCategory.FRAMEWORK, ["angular", "angularjs", "angular.js", "angular 2+"]),
    SkillDefinition("Svelte", SkillCategory.FRAMEWORK, ["svelte", "sveltekit"]),
    SkillDefinition("Django", SkillCategory.FRAMEWORK, ["django", "django rest framework", "drf"]),
    SkillDefinition("Flask", SkillCategory.FRAMEWORK, ["flask"]),
    SkillDefinition("FastAPI", SkillCategory.FRAMEWORK, ["fastapi", "fast api"]),
    SkillDefinition("Express.js", SkillCategory.FRAMEWORK, ["express", "expressjs", "express.js"]),
    SkillDefinition("Node.js", SkillCategory.FRAMEWORK, ["node", "nodejs", "node.js"]),
    SkillDefinition("NestJS", SkillCategory.FRAMEWORK, ["nestjs", "nest.js"]),
    SkillDefinition("Spring Boot", SkillCategory.FRAMEWORK, ["spring", "spring boot", "spring framework", "spring mvc"]),
    SkillDefinition(".NET", SkillCategory.FRAMEWORK, [".net", ".net core", "dotnet", "asp.net", "asp.net core", "dotnet core"]),
    SkillDefinition("Ruby on Rails", SkillCategory.FRAMEWORK, ["rails", "ruby on rails"]),
    SkillDefinition("Laravel", SkillCategory.FRAMEWORK, ["laravel"]),
    SkillDefinition("Flutter", SkillCategory.FRAMEWORK, ["flutter"]),
    SkillDefinition("React Native", SkillCategory.FRAMEWORK, ["react native"]),
    SkillDefinition("Redux", SkillCategory.FRAMEWORK, ["redux", "redux toolkit", "rtk"]),
    SkillDefinition("GraphQL", SkillCategory.FRAMEWORK, ["graphql", "apollo", "apollo graphql"]),
    SkillDefinition("REST API", SkillCategory.FRAMEWORK, ["rest", "rest api", "restful", "restful api", "restful apis", "rest apis", "web apis"]),
    SkillDefinition("gRPC", SkillCategory.FRAMEWORK, ["grpc", "protobuf", "protocol buffers"]),
    SkillDefinition("Tailwind CSS", SkillCategory.FRAMEWORK, ["tailwind", "tailwindcss", "tailwind css"]),
    SkillDefinition("Bootstrap", SkillCategory.FRAMEWORK, ["bootstrap", "bootstrap 5"]),
    SkillDefinition("Material UI", SkillCategory.FRAMEWORK, ["mui", "material ui", "material-ui"]),
    SkillDefinition("Electron", SkillCategory.FRAMEWORK, ["electron", "electronjs"]),

    # -------------------------------------------------------------
    # Databases
    # -------------------------------------------------------------
    SkillDefinition("PostgreSQL", SkillCategory.DATABASE, ["postgresql", "postgres", "psql", "postgre"]),
    SkillDefinition("MySQL", SkillCategory.DATABASE, ["mysql"]),
    SkillDefinition("MongoDB", SkillCategory.DATABASE, ["mongodb", "mongo", "nosql mongodb"]),
    SkillDefinition("Redis", SkillCategory.DATABASE, ["redis"]),
    SkillDefinition("SQLite", SkillCategory.DATABASE, ["sqlite", "sqlite3"]),
    SkillDefinition("Oracle Database", SkillCategory.DATABASE, ["oracle db", "oracle database", "oracle 19c", "oracle sql"]),
    SkillDefinition("Microsoft SQL Server", SkillCategory.DATABASE, ["sql server", "mssql", "ms sql server", "microsoft sql"]),
    SkillDefinition("DynamoDB", SkillCategory.DATABASE, ["dynamodb", "aws dynamodb"]),
    SkillDefinition("Cassandra", SkillCategory.DATABASE, ["cassandra", "apache cassandra"]),
    SkillDefinition("Elasticsearch", SkillCategory.DATABASE, ["elasticsearch", "elastic search", "elastic stack", "elk"]),
    SkillDefinition("Neo4j", SkillCategory.DATABASE, ["neo4j", "graph database"]),
    SkillDefinition("Firebase", SkillCategory.DATABASE, ["firebase", "firestore", "realtime database"]),
    SkillDefinition("Supabase", SkillCategory.DATABASE, ["supabase"]),
    SkillDefinition("Snowflake", SkillCategory.DATABASE, ["snowflake", "snowflake data warehouse"]),
    SkillDefinition("BigQuery", SkillCategory.DATABASE, ["bigquery", "google bigquery"]),
    SkillDefinition("MariaDB", SkillCategory.DATABASE, ["mariadb"]),
    SkillDefinition("ClickHouse", SkillCategory.DATABASE, ["clickhouse"]),
    SkillDefinition("Prisma", SkillCategory.DATABASE, ["prisma", "prisma orm"]),
    SkillDefinition("SQLAlchemy", SkillCategory.DATABASE, ["sqlalchemy"]),

    # -------------------------------------------------------------
    # Cloud & DevOps
    # -------------------------------------------------------------
    SkillDefinition("AWS", SkillCategory.CLOUD_DEVOPS, ["aws", "amazon web services", "ec2", "s3", "lambda", "ecs", "eks", "rds", "cloudformation"]),
    SkillDefinition("Google Cloud Platform", SkillCategory.CLOUD_DEVOPS, ["gcp", "google cloud", "google cloud platform", "gke", "cloud run", "app engine"]),
    SkillDefinition("Microsoft Azure", SkillCategory.CLOUD_DEVOPS, ["azure", "microsoft azure", "azure devops", "azure functions", "aks"]),
    SkillDefinition("Docker", SkillCategory.CLOUD_DEVOPS, ["docker", "containerization", "containers", "dockerfile", "docker-compose"]),
    SkillDefinition("Kubernetes", SkillCategory.CLOUD_DEVOPS, ["k8s", "kubernetes", "helm", "kubectl"]),
    SkillDefinition("Terraform", SkillCategory.CLOUD_DEVOPS, ["terraform", "iac", "infrastructure as code"]),
    SkillDefinition("Ansible", SkillCategory.CLOUD_DEVOPS, ["ansible"]),
    SkillDefinition("Jenkins", SkillCategory.CLOUD_DEVOPS, ["jenkins", "ci/cd", "ci cd", "continuous integration", "continuous deployment"]),
    SkillDefinition("GitHub Actions", SkillCategory.CLOUD_DEVOPS, ["github actions", "github action", "gh actions"]),
    SkillDefinition("GitLab CI", SkillCategory.CLOUD_DEVOPS, ["gitlab ci", "gitlab ci/cd"]),
    SkillDefinition("Linux", SkillCategory.CLOUD_DEVOPS, ["linux", "ubuntu", "debian", "centos", "redhat", "rhel", "unix"]),
    SkillDefinition("Nginx", SkillCategory.CLOUD_DEVOPS, ["nginx"]),
    SkillDefinition("Apache HTTP Server", SkillCategory.CLOUD_DEVOPS, ["apache", "httpd"]),
    SkillDefinition("Kafka", SkillCategory.CLOUD_DEVOPS, ["kafka", "apache kafka"]),
    SkillDefinition("RabbitMQ", SkillCategory.CLOUD_DEVOPS, ["rabbitmq", "message queue", "amqp"]),
    SkillDefinition("Prometheus", SkillCategory.CLOUD_DEVOPS, ["prometheus"]),
    SkillDefinition("Grafana", SkillCategory.CLOUD_DEVOPS, ["grafana"]),
    SkillDefinition("Datadog", SkillCategory.CLOUD_DEVOPS, ["datadog"]),
    SkillDefinition("ArgoCD", SkillCategory.CLOUD_DEVOPS, ["argocd", "argo cd"]),

    # -------------------------------------------------------------
    # AI / ML & Data Science
    # -------------------------------------------------------------
    SkillDefinition("Machine Learning", SkillCategory.AI_ML, ["machine learning", "ml", "supervised learning", "unsupervised learning", "reinforcement learning"]),
    SkillDefinition("Deep Learning", SkillCategory.AI_ML, ["deep learning", "dl", "neural networks", "cnn", "rnn", "lstm"]),
    SkillDefinition("Natural Language Processing", SkillCategory.AI_ML, ["nlp", "natural language processing", "text mining", "ner", "sentiment analysis"]),
    SkillDefinition("Computer Vision", SkillCategory.AI_ML, ["computer vision", "cv", "opencv", "image processing", "object detection", "yolo"]),
    SkillDefinition("PyTorch", SkillCategory.AI_ML, ["pytorch", "torch"]),
    SkillDefinition("TensorFlow", SkillCategory.AI_ML, ["tensorflow", "keras"]),
    SkillDefinition("Scikit-Learn", SkillCategory.AI_ML, ["scikit-learn", "sklearn", "scikit learn"]),
    SkillDefinition("Pandas", SkillCategory.AI_ML, ["pandas"]),
    SkillDefinition("NumPy", SkillCategory.AI_ML, ["numpy"]),
    SkillDefinition("SciPy", SkillCategory.AI_ML, ["scipy"]),
    SkillDefinition("Data Science", SkillCategory.AI_ML, ["data science"]),
    SkillDefinition("Data Analysis", SkillCategory.AI_ML, ["data analysis", "exploratory data analysis", "eda", "data analytics"]),
    SkillDefinition("Data Preprocessing", SkillCategory.AI_ML, ["data preprocessing", "data pre-processing", "preprocessing"]),
    SkillDefinition("Data Cleaning", SkillCategory.AI_ML, ["data cleaning", "data munging", "data wrangling"]),
    SkillDefinition("Statistical Modeling", SkillCategory.AI_ML, ["statistical modeling", "statistical models"]),
    SkillDefinition("Statistics", SkillCategory.AI_ML, ["statistics", "statistical analysis", "hypothesis testing", "probability", "inferential statistics"]),
    SkillDefinition("Data Visualization", SkillCategory.AI_ML, ["data visualization", "matplotlib", "seaborn", "plotly"]),
    SkillDefinition("Tableau", SkillCategory.AI_ML, ["tableau", "tableau desktop", "tableau server", "tableau public"]),
    SkillDefinition("Power BI", SkillCategory.AI_ML, ["power bi", "powerbi", "microsoft power bi", "ms power bi", "power bi desktop", "dax"]),
    SkillDefinition("Feature Engineering", SkillCategory.AI_ML, ["feature engineering", "feature selection", "feature extraction"]),
    SkillDefinition("Logistic Regression", SkillCategory.AI_ML, ["logistic regression"]),
    SkillDefinition("Support Vector Machines", SkillCategory.AI_ML, ["svm", "support vector machines", "support vector machine"]),
    SkillDefinition("TF-IDF", SkillCategory.AI_ML, ["tf-idf", "tfidf", "term frequency inverse document frequency"]),
    SkillDefinition("Cosine Similarity", SkillCategory.AI_ML, ["cosine similarity", "similarity scoring"]),
    SkillDefinition("Tokenization", SkillCategory.AI_ML, ["tokenization", "text tokenization"]),
    SkillDefinition("Transformers", SkillCategory.AI_ML, ["transformers", "huggingface", "hugging face", "bert", "gpt", "roberta", "t5"]),
    SkillDefinition("Large Language Models", SkillCategory.AI_ML, ["llm", "llms", "large language models", "generative ai", "genai", "prompt engineering", "fine-tuning", "rag", "retrieval augmented generation"]),
    SkillDefinition("LangChain", SkillCategory.AI_ML, ["langchain", "langgraph", "llamaindex", "llama index"]),
    SkillDefinition("Vector Databases", SkillCategory.AI_ML, ["vector database", "vector db", "pinecone", "chromadb", "chroma", "weaviate", "qdrant", "milvus", "faiss"]),
    SkillDefinition("spaCy", SkillCategory.AI_ML, ["spacy"]),
    SkillDefinition("NLTK", SkillCategory.AI_ML, ["nltk"]),
    SkillDefinition("Apache Spark", SkillCategory.AI_ML, ["spark", "pyspark", "apache spark"]),
    SkillDefinition("Airflow", SkillCategory.AI_ML, ["airflow", "apache airflow"]),
    SkillDefinition("MLOps", SkillCategory.AI_ML, ["mlops", "mlflow", "kubeflow", "weights & biases", "wandb", "model deployment", "model monitoring"]),

    # -------------------------------------------------------------
    # Developer Tools & Methodologies
    # -------------------------------------------------------------
    SkillDefinition("Microsoft Excel", SkillCategory.DEVELOPER_TOOLS, ["excel", "microsoft excel", "ms excel", "vba", "spreadsheets", "pivot tables", "vlookup"]),
    SkillDefinition("Reporting", SkillCategory.DEVELOPER_TOOLS, ["reporting", "business reporting", "dashboarding", "dashboards", "bi reporting"]),
    SkillDefinition("Git", SkillCategory.DEVELOPER_TOOLS, ["git", "github", "gitlab", "bitbucket", "version control"]),
    SkillDefinition("Postman", SkillCategory.DEVELOPER_TOOLS, ["postman", "insomnia", "swagger", "openapi"]),
    SkillDefinition("JIRA", SkillCategory.DEVELOPER_TOOLS, ["jira", "confluence", "trello", "asana"]),
    SkillDefinition("Agile", SkillCategory.DEVELOPER_TOOLS, ["agile", "scrum", "kanban", "sprints", "agile methodologies", "agile development"]),
    SkillDefinition("Unit Testing", SkillCategory.DEVELOPER_TOOLS, ["unit testing", "pytest", "jest", "junit", "mocha", "chai", "cypress", "selenium", "playwright", "test-driven development", "tdd"]),
    SkillDefinition("Microservices", SkillCategory.DEVELOPER_TOOLS, ["microservices", "microservice architecture", "distributed systems", "service-oriented architecture", "soa"]),
    SkillDefinition("Design Patterns", SkillCategory.DEVELOPER_TOOLS, ["design patterns", "solid principles", "clean code", "system design", "software architecture"]),
    SkillDefinition("Webpack", SkillCategory.DEVELOPER_TOOLS, ["webpack", "vite", "esbuild", "turbopack", "babel"]),
    SkillDefinition("Vite", SkillCategory.DEVELOPER_TOOLS, ["vite", "vitejs"]),
    SkillDefinition("VS Code", SkillCategory.DEVELOPER_TOOLS, ["vs code", "vscode", "visual studio code"]),
    SkillDefinition("Windows", SkillCategory.DEVELOPER_TOOLS, ["windows", "ms windows", "windows os"]),
    SkillDefinition("MERN Stack", SkillCategory.FRAMEWORK, ["mern", "mern stack"]),

    # -------------------------------------------------------------
    # Soft Skills & Leadership
    # -------------------------------------------------------------
    SkillDefinition("Communication", SkillCategory.SOFT_SKILL, ["communication", "verbal communication", "written communication", "presentation skills", "interpersonal skills"]),
    SkillDefinition("Leadership", SkillCategory.SOFT_SKILL, ["leadership", "team leadership", "mentorship", "mentoring", "team management", "leading"]),
    SkillDefinition("Problem Solving", SkillCategory.SOFT_SKILL, ["problem solving", "problem-solving", "analytical thinking", "critical thinking", "troubleshooting", "debugging"]),
    SkillDefinition("Teamwork", SkillCategory.SOFT_SKILL, ["teamwork", "collaboration", "cross-functional collaboration", "cross functional team", "team player"]),
    SkillDefinition("Time Management", SkillCategory.SOFT_SKILL, ["time management", "prioritization", "multitasking", "organizational skills"]),
    SkillDefinition("Adaptability", SkillCategory.SOFT_SKILL, ["adaptability", "flexibility", "fast learner", "quick learner", "continuous learning"]),
    SkillDefinition("Creativity", SkillCategory.SOFT_SKILL, ["creativity", "innovation", "innovative thinking"]),
    SkillDefinition("Project Management", SkillCategory.SOFT_SKILL, ["project management", "stakeholder management", "product management", "scrum master"]),
]

# Fast lookup index building
_ALIAS_TO_SKILL: Dict[str, SkillDefinition] = {}
for definition in SKILL_DEFINITIONS:
    # Index canonical name
    _ALIAS_TO_SKILL[definition.canonical_name.lower()] = definition
    # Index all aliases
    for alias in definition.aliases:
        _ALIAS_TO_SKILL[alias.lower()] = definition


def get_skill_lookup() -> Dict[str, SkillDefinition]:
    """Returns the pre-indexed skill lookup table."""
    return _ALIAS_TO_SKILL


def get_all_skill_definitions() -> List[SkillDefinition]:
    """Returns all skill definitions."""
    return SKILL_DEFINITIONS
