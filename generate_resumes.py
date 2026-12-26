"""
Generate 150 realistic DOCX resumes in the 'resumes/' folder.
Each resume has a unique name, email, phone, skills, education, and experience.
"""
import os
import random
from docx import Document
from docx.shared import Pt, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH

OUTPUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "resumes")
NUM_RESUMES = 150

FIRST_NAMES = [
    "Aarav", "Aditi", "Aiden", "Aisha", "Akash", "Alex", "Amara", "Amit", "Ana", "Ananya",
    "Andrew", "Angela", "Arjun", "Ava", "Ben", "Bhavya", "Carlos", "Chloe", "Daniel", "Deepa",
    "Derek", "Diana", "Elena", "Ethan", "Fatima", "Felix", "Grace", "Harsh", "Hassan", "Iris",
    "James", "Jasmine", "Jay", "Julia", "Karan", "Kate", "Kevin", "Layla", "Leo", "Lily",
    "Lucas", "Maya", "Meera", "Michael", "Mira", "Nadia", "Nathan", "Neha", "Noah", "Olivia",
    "Omar", "Pallavi", "Patrick", "Priya", "Rahul", "Ravi", "Rebecca", "Rohan", "Ryan", "Sahil",
    "Samantha", "Sanjay", "Sara", "Shreya", "Simon", "Sneha", "Sophia", "Tanvi", "Tyler", "Varun",
    "Victoria", "Vikram", "Vivek", "Yuki", "Zara",
]

LAST_NAMES = [
    "Agarwal", "Ahmed", "Anderson", "Banerjee", "Brown", "Carter", "Chakraborty", "Chen", "Clark",
    "Das", "Davis", "Desai", "Garcia", "Ghosh", "Gupta", "Harris", "Hernandez", "Iyer", "Jackson",
    "Jain", "Johnson", "Jones", "Kapoor", "Khan", "Kim", "Kumar", "Lee", "Lopez", "Malik",
    "Martinez", "Mehta", "Miller", "Mishra", "Moore", "Mukherjee", "Nair", "Nguyen", "Patel",
    "Rao", "Reddy", "Robinson", "Rodriguez", "Roy", "Sharma", "Singh", "Smith", "Taylor",
    "Thomas", "Thompson", "Verma", "Wang", "White", "Williams", "Wilson", "Wright", "Yang",
]

DOMAINS = ["gmail.com", "outlook.com", "yahoo.com", "hotmail.com", "protonmail.com"]

SKILL_POOLS = {
    "Frontend": ["HTML", "CSS", "JavaScript", "TypeScript", "React", "Angular", "Vue.js", "Svelte", "Next.js", "Tailwind CSS", "Bootstrap", "SASS", "Webpack", "Figma"],
    "Backend": ["Python", "Java", "Node.js", "Express.js", "Django", "Flask", "FastAPI", "Spring Boot", "Go", "Ruby on Rails", "PHP", "Laravel", "ASP.NET", "GraphQL"],
    "Database": ["MySQL", "PostgreSQL", "MongoDB", "Redis", "SQLite", "Firebase", "DynamoDB", "Cassandra", "Elasticsearch", "Oracle"],
    "DevOps": ["Docker", "Kubernetes", "AWS", "Azure", "GCP", "Jenkins", "CI/CD", "Terraform", "Ansible", "Linux", "Nginx", "GitHub Actions"],
    "Data Science": ["Python", "Pandas", "NumPy", "Scikit-learn", "TensorFlow", "PyTorch", "Keras", "Matplotlib", "Seaborn", "Jupyter", "SQL", "R", "Spark", "Hadoop"],
    "Mobile": ["React Native", "Flutter", "Swift", "Kotlin", "Android SDK", "iOS Development", "Dart", "Xcode", "Firebase"],
    "General": ["Git", "REST APIs", "Agile", "Scrum", "JIRA", "Problem Solving", "Data Structures", "Algorithms", "OOP", "System Design", "Microservices"],
}

UNIVERSITIES = [
    "MIT", "Stanford University", "IIT Delhi", "IIT Bombay", "NIT Trichy",
    "University of California, Berkeley", "Carnegie Mellon University",
    "University of Michigan", "Georgia Tech", "University of Texas at Austin",
    "BITS Pilani", "VIT Vellore", "Delhi University", "University of Toronto",
    "National University of Singapore", "ETH Zurich", "University of Oxford",
    "Harvard University", "Columbia University", "University of Washington",
]

DEGREES = [
    ("B.Tech", "Computer Science"),
    ("B.Tech", "Information Technology"),
    ("B.Tech", "Electronics and Communication"),
    ("B.Sc", "Computer Science"),
    ("B.E", "Software Engineering"),
    ("M.Tech", "Computer Science"),
    ("M.Tech", "Artificial Intelligence"),
    ("M.Sc", "Data Science"),
    ("MBA", "Information Technology"),
    ("M.S", "Computer Science"),
]

COMPANIES = [
    "Google", "Microsoft", "Amazon", "Meta", "Apple", "Netflix", "Uber",
    "Spotify", "Salesforce", "Adobe", "Oracle", "IBM", "Infosys", "TCS",
    "Wipro", "Accenture", "Deloitte", "Cognizant", "HCL Technologies",
    "Flipkart", "Swiggy", "Zomato", "Paytm", "Razorpay", "Freshworks",
    "Zoho", "Atlassian", "Stripe", "Shopify", "Airbnb", "Twitter",
    "LinkedIn", "Slack", "Dropbox", "ByteDance", "Samsung", "Intel",
]

TITLES = [
    "Software Engineer", "Frontend Developer", "Backend Developer",
    "Full Stack Developer", "Data Scientist", "ML Engineer",
    "DevOps Engineer", "Mobile Developer", "Cloud Engineer",
    "Software Architect", "QA Engineer", "Data Analyst",
    "Systems Engineer", "Site Reliability Engineer", "Product Engineer",
]

CERTIFICATIONS = [
    "AWS Certified Solutions Architect", "Google Cloud Professional",
    "Azure Fundamentals (AZ-900)", "Certified Kubernetes Administrator",
    "TensorFlow Developer Certificate", "Meta Frontend Developer",
    "IBM Data Science Professional", "Oracle Java SE Certification",
    "Cisco CCNA", "CompTIA Security+", "Scrum Master (CSM)",
    "Google Data Analytics Certificate", "HashiCorp Terraform Associate",
]


def random_phone():
    return f"+91 {random.randint(70000, 99999)} {random.randint(10000, 99999)}"


def random_skills():
    # Pick 2-3 categories, then 3-5 skills from each
    categories = random.sample(list(SKILL_POOLS.keys()), k=random.randint(2, 3))
    skills = []
    for cat in categories:
        skills.extend(random.sample(SKILL_POOLS[cat], k=min(random.randint(3, 5), len(SKILL_POOLS[cat]))))
    return skills


def random_experience(skills):
    entries = []
    num_jobs = random.randint(1, 3)
    year = random.randint(2020, 2025)
    for _ in range(num_jobs):
        company = random.choice(COMPANIES)
        title = random.choice(TITLES)
        duration = random.randint(1, 3)
        start = year - duration
        tech = ", ".join(random.sample(skills, k=min(3, len(skills))))
        bullets = [
            f"Developed and maintained applications using {tech}.",
            f"Collaborated with cross-functional teams to deliver features on time.",
            f"Optimized system performance, reducing latency by {random.randint(15, 60)}%.",
            f"Wrote unit and integration tests achieving {random.randint(80, 98)}% code coverage.",
            f"Participated in code reviews and mentored junior developers.",
            f"Designed RESTful APIs serving {random.randint(10, 500)}K+ daily requests.",
            f"Implemented CI/CD pipelines reducing deployment time by {random.randint(30, 70)}%.",
        ]
        entries.append({
            "company": company,
            "title": title,
            "period": f"{start} — {year}",
            "bullets": random.sample(bullets, k=random.randint(2, 4)),
        })
        year = start
    return entries


def build_resume(idx):
    first = random.choice(FIRST_NAMES)
    last = random.choice(LAST_NAMES)
    name = f"{first} {last}"
    email = f"{first.lower()}.{last.lower()}{random.randint(1, 99)}@{random.choice(DOMAINS)}"
    phone = random_phone()
    skills = random_skills()
    degree, field = random.choice(DEGREES)
    university = random.choice(UNIVERSITIES)
    grad_year = random.randint(2015, 2024)
    experience = random_experience(skills)
    certs = random.sample(CERTIFICATIONS, k=random.randint(0, 3))

    doc = Document()

    # Margins
    for section in doc.sections:
        section.top_margin = Inches(0.6)
        section.bottom_margin = Inches(0.6)
        section.left_margin = Inches(0.7)
        section.right_margin = Inches(0.7)

    # Name
    heading = doc.add_paragraph()
    heading.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = heading.add_run(name)
    run.bold = True
    run.font.size = Pt(22)

    # Contact
    contact = doc.add_paragraph()
    contact.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = contact.add_run(f"{email}  •  {phone}")
    run.font.size = Pt(10)

    # Summary
    doc.add_paragraph()
    h = doc.add_paragraph()
    run = h.add_run("PROFESSIONAL SUMMARY")
    run.bold = True
    run.font.size = Pt(12)
    years_exp = sum(random.randint(1, 3) for _ in experience)
    summary_tech = ", ".join(random.sample(skills, k=min(4, len(skills))))
    doc.add_paragraph(
        f"Results-driven software professional with {years_exp}+ years of experience "
        f"specializing in {summary_tech}. Passionate about building scalable, "
        f"high-performance applications and delivering impactful solutions."
    )

    # Skills
    h = doc.add_paragraph()
    run = h.add_run("TECHNICAL SKILLS")
    run.bold = True
    run.font.size = Pt(12)
    doc.add_paragraph(", ".join(skills))

    # Experience
    h = doc.add_paragraph()
    run = h.add_run("EXPERIENCE")
    run.bold = True
    run.font.size = Pt(12)
    for job in experience:
        p = doc.add_paragraph()
        run = p.add_run(f"{job['title']} — {job['company']}")
        run.bold = True
        run.font.size = Pt(11)
        p2 = doc.add_paragraph()
        run2 = p2.add_run(job["period"])
        run2.italic = True
        run2.font.size = Pt(10)
        for bullet in job["bullets"]:
            doc.add_paragraph(bullet, style="List Bullet")

    # Education
    h = doc.add_paragraph()
    run = h.add_run("EDUCATION")
    run.bold = True
    run.font.size = Pt(12)
    p = doc.add_paragraph()
    run = p.add_run(f"{degree} in {field}")
    run.bold = True
    doc.add_paragraph(f"{university}, {grad_year}")

    # Certifications
    if certs:
        h = doc.add_paragraph()
        run = h.add_run("CERTIFICATIONS")
        run.bold = True
        run.font.size = Pt(12)
        for cert in certs:
            doc.add_paragraph(cert, style="List Bullet")

    # Save
    safe_name = name.replace(" ", "_")
    filename = f"{safe_name}_{idx:03d}.docx"
    doc.save(os.path.join(OUTPUT_DIR, filename))
    return filename


if __name__ == "__main__":
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    print(f"Generating {NUM_RESUMES} resumes in '{OUTPUT_DIR}'...")
    for i in range(1, NUM_RESUMES + 1):
        fname = build_resume(i)
        if i % 25 == 0:
            print(f"  {i}/{NUM_RESUMES} done")
    print(f"Done! {NUM_RESUMES} resumes saved to '{OUTPUT_DIR}/'")
