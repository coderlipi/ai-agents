"""Runs the live checks for Parts 3 to 6 with ONE hidden key prompt. Real calls, small cost (a few cents at most)."""
import getpass, os, runpy
os.environ["OPENAI_API_KEY"] = getpass.getpass("Paste your OpenAI API key and press Enter (it will not show): ").strip()
os.environ["COURSE_KEY_READY"] = "1"
HERE = os.path.dirname(os.path.abspath(__file__))
for part, script in [("part3", "run_live3.py"), ("part4", "run_attack.py"), ("part5", "run_eval_live.py")]:
    print(f"\n################ {part}/{script} ################")
    folder = os.path.join(HERE, part)
    os.chdir(folder)
    import sys; sys.path.insert(0, folder)
    runpy.run_path(os.path.join(folder, script), run_name="__main__")
