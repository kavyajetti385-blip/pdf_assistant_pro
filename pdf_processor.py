from pypdf import PdfReader

def extract_text_from_pdf(pdf_file):
    try:
        reader = PdfReader(pdf_file)

        pages = []

        for page_number, page in enumerate(reader.pages, start=1):
            text = page.extract_text() or ""

            if text.strip():
                pages.append({
                    "page": page_number,
                    "text": text.strip()
                })

        return pages

    except Exception as error:
        raise ValueError(f"PDF reading error: {error}")