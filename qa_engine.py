import re

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


def split_into_chunks(pages, chunk_size=120):

    chunks = []

    for page in pages:

        if isinstance(page, dict):
            text = str(page.get("text", ""))
            page_number = page.get("page", 1)
            filename = page.get("filename", "Unknown PDF")
        else:
            text = str(page)
            page_number = 1
            filename = "Unknown PDF"

        words = text.split()

        for start in range(0, len(words), chunk_size):

            chunk_text = " ".join(
                words[start:start + chunk_size]
            )

            if chunk_text.strip():
                chunks.append({
                    "text": chunk_text,
                    "page": page_number,
                    "filename": filename
                })

    return chunks


def find_answer(pages, question):

    if isinstance(question, list):
        question = " ".join(str(x) for x in question)

    question = str(question).strip()

    if not question:
        return {
            "answer": "Please enter a question.",
            "score": 0,
            "page": None,
            "filename": None
        }

    if not pages:
        return {
            "answer": "Please upload a PDF first.",
            "score": 0,
            "page": None,
            "filename": None
        }

    chunks = split_into_chunks(pages)

    if not chunks:
        return {
            "answer": "No readable text found in the PDF.",
            "score": 0,
            "page": None,
            "filename": None
        }

    try:

        documents = [
            chunk["text"] for chunk in chunks
        ]

        documents.append(question)

        vectorizer = TfidfVectorizer(
            stop_words="english",
            ngram_range=(1, 2)
        )

        matrix = vectorizer.fit_transform(documents)

        similarities = cosine_similarity(
            matrix[-1],
            matrix[:-1]
        ).flatten()

        ranked_indices = similarities.argsort()[::-1]

        relevant_chunks = []

        for index in ranked_indices[:3]:

            score = float(similarities[index])

            if score >= 0.05:
                relevant_chunks.append(
                    (chunks[index], score)
                )

        if not relevant_chunks:
            return {
                "answer": "Sorry, no relevant information was found in your PDFs.",
                "score": float(similarities.max()),
                "page": None,
                "filename": None
            }

        answer_parts = []

        for chunk, score in relevant_chunks:

            answer_parts.append(chunk["text"])

        best_chunk, best_score = relevant_chunks[0]

        answer = "\n\n".join(answer_parts)

        sources = [
            {
                "filename": chunk["filename"],
                "page": chunk["page"]
            }
            for chunk, score in relevant_chunks
        ]

        return {
            "answer": answer,
            "score": best_score,
            "page": best_chunk["page"],
            "filename": best_chunk["filename"],
            "sources": sources
        }

    except ValueError:

        return {
            "answer": "Unable to find matching information. Try another question.",
            "score": 0,
            "page": None,
            "filename": None
        }