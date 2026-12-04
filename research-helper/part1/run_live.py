"""Asks for your OpenAI key (typing is hidden), uses it only inside this run, then runs the live smoke test."""
import getpass, os, runpy
os.environ["OPENAI_API_KEY"] = getpass.getpass("Paste your OpenAI API key and press Enter (it will not show): ").strip()
runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), "smoke_live_openai.py"), run_name="__main__")
