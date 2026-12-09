"""Creates sample/sample_resume.pdf, a FAKE resume so the repo has no personal data."""
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

LINES = [
    ("Aarav Mehta", 20), ("Senior Full-Stack Engineer", 12),
    ("aarav.mehta@example.com | +91 90000 00000 | Pune, India", 10), ("", 8),
    ("SUMMARY", 12),
    ("Full-stack engineer with 9 years of experience building web platforms in Python, .NET and Angular.", 10),
    ("Led teams of up to 8 engineers and moved 3 products from monolith to microservices on AWS.", 10), ("", 8),
    ("SKILLS", 12),
    ("Languages: Python, C#, TypeScript, SQL", 10),
    ("Frameworks: FastAPI, ASP.NET Core, Angular, React", 10),
    ("Cloud: AWS (Lambda, ECS, S3, SQS, RDS), Azure (App Service, Blob Storage)", 10),
    ("AI: LangChain, OpenAI API, RAG, vector databases", 10), ("", 8),
    ("EXPERIENCE", 12),
    ("Tech Lead - NorthWind Retail Pvt Ltd (2021 - Present)", 11),
    ("- Led 8 engineers delivering an e-commerce platform serving 2M monthly users.", 10),
    ("- Cut API response time by 45% by introducing caching and async processing.", 10),
    ("- Built an internal AI assistant using RAG that reduced support tickets by 30%.", 10),
    ("Senior Developer - BlueOrbit Technologies (2017 - 2021)", 11),
    ("- Designed a multi-tenant ERP backend in C# and SQL Server for 120 clients.", 10),
    ("- Migrated three services to AWS Lambda and ECS, saving 25% in hosting cost.", 10),
    ("Software Engineer - Pixel Labs (2014 - 2017)", 11),
    ("- Developed Angular dashboards and REST APIs for telecom billing.", 10), ("", 8),
    ("PROJECTS", 12),
    ("SupportBot - RAG assistant over company docs (Python, LangChain, Chroma)", 10),
    ("FleetTrack - IoT vehicle tracking dashboard (Angular, MQTT, AWS IoT)", 10), ("", 8),
    ("EDUCATION", 12),
    ("B.Tech in Computer Science - Savitribai Phule Pune University (2010 - 2014)", 10),
]

c = canvas.Canvas("sample/sample_resume.pdf", pagesize=A4)
y = 800
for text, size in LINES:
    c.setFont("Helvetica-Bold" if size >= 11 else "Helvetica", size)
    c.drawString(50, y, text)
    y -= size + 6
c.save()
print("sample/sample_resume.pdf created")
