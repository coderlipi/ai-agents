"""Renders preview.html with the fake sample resume and a pre-filled chat (no API key needed)."""
from sitegen import render_site

P = {
    "name": "Aarav Mehta", "headline": "Senior Full-Stack Engineer · Python, .NET, AWS",
    "summary": "Full-stack engineer with 9 years of experience building web platforms. Led teams of up to 8 engineers and moved 3 products from monolith to microservices on AWS.",
    "email": "aarav.mehta@example.com",
    "skills": [
        {"group": "Languages", "items": ["Python", "C#", "TypeScript", "SQL"]},
        {"group": "Frameworks", "items": ["FastAPI", "ASP.NET Core", "Angular", "React"]},
        {"group": "Cloud", "items": ["AWS Lambda", "ECS", "S3", "SQS", "Azure"]},
        {"group": "AI", "items": ["LangChain", "OpenAI API", "RAG"]},
    ],
    "experience": [
        {"role": "Tech Lead", "company": "NorthWind Retail", "period": "2021 - Present",
         "bullets": ["Led 8 engineers delivering an e-commerce platform serving 2M monthly users.",
                     "Cut API response time by 45% with caching and async processing.",
                     "Built an internal RAG assistant that reduced support tickets by 30%."]},
        {"role": "Senior Developer", "company": "BlueOrbit Technologies", "period": "2017 - 2021",
         "bullets": ["Designed a multi-tenant ERP backend for 120 clients.", "Saved 25% hosting cost moving services to AWS Lambda and ECS."]},
    ],
    "projects": [
        {"name": "SupportBot", "description": "RAG assistant over company docs.", "tech": ["Python", "LangChain", "Chroma"]},
        {"name": "FleetTrack", "description": "IoT vehicle tracking dashboard.", "tech": ["Angular", "MQTT", "AWS IoT"]},
    ],
    "education": [{"degree": "B.Tech in Computer Science", "school": "Savitribai Phule Pune University", "period": "2010 - 2014"}],
}

DEMO = """<script>
if(!location.search.includes("nochat")){openChat();
add('me','Have you led a team and how big?');
add('ai','Yes. At NorthWind Retail I led 8 engineers building an e-commerce platform that serves 2M monthly users.');
add('me','Do you know Rust?');
add('ai',"I don't have Rust in my resume. I've logged your question and can book a call if you'd like to discuss it.");
document.getElementById('sug').innerHTML='';}
</script>"""

html = render_site(P, "demo").replace("</body>", DEMO + "</body>")
open("preview.html", "w", encoding="utf-8").write(html)
print("preview.html written")
