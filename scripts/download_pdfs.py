"""Download Amazon financial PDFs for the RAG knowledge base."""

from pathlib import Path

import httpx

PDF_DIR = Path(__file__).resolve().parents[1] / "data" / "pdfs"

PDFS = {
    "amazon-2023-annual-report.pdf": (
        "https://s2.q4cdn.com/299287126/files/doc_financials/2024/ar/"
        "Amazon-com-Inc-2023-Annual-Report.pdf"
    ),
    "amazon-q2-2024-earnings.pdf": (
        "https://s2.q4cdn.com/299287126/files/doc_financials/2024/q2/"
        "AMZN-Q2-2024-Earnings-Release.pdf"
    ),
    "amazon-q3-2024-earnings.pdf": (
        "https://s2.q4cdn.com/299287126/files/doc_financials/2024/q3/"
        "AMZN-Q3-2024-Earnings-Release.pdf"
    ),
}


def download_pdfs():
    PDF_DIR.mkdir(parents=True, exist_ok=True)

    for filename, url in PDFS.items():
        filepath = PDF_DIR / filename
        if filepath.exists():
            print(f"Already exists: {filename}")
            continue

        print(f"Downloading {filename}...")
        response = httpx.get(url, follow_redirects=True, timeout=60)
        response.raise_for_status()
        filepath.write_bytes(response.content)
        print(f"Saved: {filepath}")

    print("Done.")


if __name__ == "__main__":
    download_pdfs()
