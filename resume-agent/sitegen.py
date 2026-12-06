"""Step 4a: profile JSON -> one HTML page that has the chat agent built in."""
# STEP 4: build the website.
# Jinja2 is a "template engine": we write the page once with blanks like
# {{ p.name }}, and Jinja fills the blanks with the real resume data.
from pathlib import Path
from jinja2 import Environment, FileSystemLoader, select_autoescape

# 1. Tell Jinja where our page template lives (the templates/ folder).
#    select_autoescape makes it safe: special characters in the resume cannot
#    break (or hijack) the page.
_env = Environment(
    loader=FileSystemLoader(Path(__file__).parent / "templates"),
    autoescape=select_autoescape(["html", "j2"]),
)


def render_site(profile: dict, agent_id: str, api_base: str = "") -> str:
    # 2. Load the template and fill it with this person's data.
    #    agent_id tells the chat window which agent to talk to.
    #    api_base is empty when the site is served by our app; it is the full
    #    address when you download the HTML and open it from your own computer.
    template = _env.get_template("site.html.j2")
    return template.render(p=profile, agent_id=agent_id, api_base=api_base)
