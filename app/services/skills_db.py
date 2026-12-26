"""
Curated Tech Skills Database
Organized by category for PhraseMatcher-based extraction.
"""

SKILLS_DB = {
    "programming_languages": [
        "Python", "Java", "JavaScript", "TypeScript", "C", "C++", "C#",
        "Go", "Golang", "Rust", "Ruby", "PHP", "Swift", "Kotlin", "Scala",
        "R", "MATLAB", "Perl", "Lua", "Dart", "Objective-C", "Shell",
        "Bash", "PowerShell", "Assembly", "Haskell", "Elixir", "Clojure",
        "F#", "Visual Basic", "COBOL", "Fortran", "Julia", "Groovy",
    ],
    "web_frameworks": [
        "Django", "Flask", "FastAPI", "Express", "Express.js", "Node.js",
        "React", "React.js", "Angular", "Vue", "Vue.js", "Svelte",
        "Next.js", "Nuxt.js", "Spring", "Spring Boot", "ASP.NET",
        "Ruby on Rails", "Rails", "Laravel", "Symfony", "CodeIgniter",
        "Gin", "Echo", "Fiber", "Actix", "Rocket", "Phoenix",
        "Gatsby", "Remix", "Astro", "SvelteKit", "Blazor",
    ],
    "databases": [
        "MySQL", "PostgreSQL", "SQLite", "MongoDB", "Redis", "Cassandra",
        "DynamoDB", "Oracle", "SQL Server", "MariaDB", "CouchDB",
        "Neo4j", "InfluxDB", "Elasticsearch", "Memcached", "Firebase",
        "Supabase", "PlanetScale", "CockroachDB", "TimescaleDB",
        "Amazon RDS", "Google Cloud SQL", "Azure SQL",
    ],
    "cloud_platforms": [
        "AWS", "Amazon Web Services", "Google Cloud", "GCP",
        "Google Cloud Platform", "Azure", "Microsoft Azure",
        "Heroku", "DigitalOcean", "Vercel", "Netlify", "Cloudflare",
        "IBM Cloud", "Oracle Cloud", "Alibaba Cloud",
    ],
    "devops_tools": [
        "Docker", "Kubernetes", "Jenkins", "GitHub Actions", "GitLab CI",
        "CircleCI", "Travis CI", "Terraform", "Ansible", "Puppet",
        "Chef", "Vagrant", "Helm", "ArgoCD", "Prometheus", "Grafana",
        "Nginx", "Apache", "Caddy", "HAProxy", "Consul", "Vault",
    ],
    "ml_ai": [
        "TensorFlow", "PyTorch", "scikit-learn", "Keras", "XGBoost",
        "LightGBM", "CatBoost", "OpenCV", "YOLO", "YOLOv5", "YOLOv8",
        "Hugging Face", "Transformers", "LangChain", "LlamaIndex",
        "spaCy", "NLTK", "Pandas", "NumPy", "SciPy", "Matplotlib",
        "Seaborn", "Plotly", "Jupyter", "Colab", "MLflow", "Kubeflow",
        "Weights & Biases", "Ray", "Dask", "Apache Spark", "PySpark",
        "MediaPipe", "Detectron2", "FastAI", "JAX",
        "Machine Learning", "Deep Learning", "Natural Language Processing",
        "NLP", "Computer Vision", "Reinforcement Learning",
        "Neural Networks", "CNN", "RNN", "LSTM", "GAN", "Transformer",
        "Large Language Models", "LLM", "RAG", "Fine-tuning",
        "Feature Engineering", "Model Deployment", "MLOps",
    ],
    "data_engineering": [
        "Apache Kafka", "Apache Airflow", "Apache Beam", "Apache Flink",
        "Apache Spark", "Hadoop", "Hive", "Presto", "Trino",
        "Snowflake", "BigQuery", "Redshift", "Databricks",
        "dbt", "Fivetran", "Airbyte", "Luigi", "Prefect", "Dagster",
        "ETL", "Data Pipeline", "Data Warehouse", "Data Lake",
    ],
    "mobile": [
        "React Native", "Flutter", "SwiftUI", "Jetpack Compose",
        "Xamarin", "Ionic", "Cordova", "Expo", "Android SDK", "iOS SDK",
        "Android", "iOS", "Mobile Development",
    ],
    "testing": [
        "Jest", "Mocha", "Chai", "Cypress", "Selenium", "Playwright",
        "Pytest", "unittest", "JUnit", "TestNG", "Mockito",
        "RSpec", "Jasmine", "Karma", "Vitest", "Testing Library",
        "Postman", "Insomnia", "SonarQube", "Load Testing", "Locust",
    ],
    "version_control": [
        "Git", "GitHub", "GitLab", "Bitbucket", "SVN", "Mercurial",
    ],
    "api_tools": [
        "REST", "REST API", "RESTful", "GraphQL", "gRPC", "WebSocket",
        "WebSockets", "SOAP", "OpenAPI", "Swagger", "API Gateway",
        "OAuth", "JWT", "API Design",
    ],
    "concepts": [
        "Microservices", "Monolith", "Serverless", "Event-Driven",
        "CQRS", "Domain-Driven Design", "DDD", "Design Patterns",
        "SOLID", "Clean Architecture", "MVC", "MVVM",
        "CI/CD", "Agile", "Scrum", "Kanban", "DevOps",
        "System Design", "Distributed Systems", "High Availability",
        "Load Balancing", "Caching", "Message Queue",
        "Object-Oriented Programming", "OOP", "Functional Programming",
        "Data Structures", "Algorithms", "Big O Notation",
        "Multithreading", "Concurrency", "Async Programming",
    ],
    "security": [
        "OWASP", "Penetration Testing", "Vulnerability Assessment",
        "Encryption", "SSL", "TLS", "HTTPS", "CORS", "CSRF", "XSS",
        "SQL Injection", "Authentication", "Authorization",
        "Identity Management", "IAM", "SSO", "SAML",
        "Cybersecurity", "Network Security", "Application Security",
    ],
    "other_tools": [
        "Linux", "Unix", "Windows Server", "macOS",
        "VS Code", "IntelliJ", "Eclipse", "Vim", "Emacs",
        "Jira", "Confluence", "Slack", "Trello", "Notion",
        "Figma", "Sketch", "Adobe XD",
        "Webpack", "Vite", "Babel", "ESLint", "Prettier",
        "npm", "yarn", "pip", "conda", "Poetry",
        "RabbitMQ", "Celery", "WebRTC",
    ],
}


def get_all_skills() -> list[str]:
    """Return a flat list of all skills from all categories."""
    all_skills = []
    for category_skills in SKILLS_DB.values():
        all_skills.extend(category_skills)
    return all_skills


def get_skills_by_category(category: str) -> list[str]:
    """Get skills for a specific category."""
    return SKILLS_DB.get(category, [])


def get_all_categories() -> list[str]:
    """Return all category names."""
    return list(SKILLS_DB.keys())


# Abbreviation / alias mapping for normalization
SKILL_ALIASES = {
    "js": "JavaScript",
    "ts": "TypeScript",
    "py": "Python",
    "node": "Node.js",
    "react.js": "React",
    "vue.js": "Vue",
    "angular.js": "Angular",
    "express.js": "Express",
    "next": "Next.js",
    "nuxt": "Nuxt.js",
    "postgres": "PostgreSQL",
    "mongo": "MongoDB",
    "k8s": "Kubernetes",
    "tf": "TensorFlow",
    "sklearn": "scikit-learn",
    "sk-learn": "scikit-learn",
    "aws": "AWS",
    "gcp": "GCP",
    "ml": "Machine Learning",
    "dl": "Deep Learning",
    "nlp": "Natural Language Processing",
    "cv": "Computer Vision",
    "rl": "Reinforcement Learning",
    "oop": "Object-Oriented Programming",
    "dsa": "Data Structures",
    "ci/cd": "CI/CD",
    "rest api": "REST API",
    "restful api": "REST API",
    "graphql api": "GraphQL",
}
