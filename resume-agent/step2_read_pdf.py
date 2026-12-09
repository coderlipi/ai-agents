# step2_read_pdf.py - Read a PDF and turn it into plain text.

from pypdf import PdfReader        # a small tool that can open PDF files

# 1. Give it a PDF file name, get all the text back.
def pdf_to_text(path):
    reader = PdfReader(path)
    pages = []
    for page in reader.pages:
        pages.append(page.extract_text() or "")   # text of one page
    return "\n".join(pages).strip()

# 2. A test: show the text of the practice resume.
if __name__ == "__main__":
    print(pdf_to_text("sample_resume.pdf"))
