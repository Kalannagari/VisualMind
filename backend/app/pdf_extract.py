"""Read PDFs in a bounded subprocess so parsing can be interrupted."""

import subprocess
import sys
from io import BytesIO

from fastapi import HTTPException


def extract_isolated(data):
    try:
        result = subprocess.run(
            [sys.executable, "-m", "app.pdf_extract"],
            input=data,
            capture_output=True,
            timeout=8,
        )
    except subprocess.TimeoutExpired:
        raise HTTPException(422, "PDF processing timed out.") from None
    if result.returncode:
        raise HTTPException(422, "This PDF is unreadable, encrypted or too large.")
    return result.stdout.decode("utf-8")


if __name__ == "__main__":
    if sys.platform.startswith("linux"):
        import resource

        resource.setrlimit(resource.RLIMIT_AS, (256 * 1024**2, 256 * 1024**2))
    from pypdf import PdfReader

    reader = PdfReader(BytesIO(sys.stdin.buffer.read(5 * 1024**2 + 1)))
    if reader.is_encrypted or len(reader.pages) > 30:
        sys.exit(2)
    parts = []
    for page in reader.pages:
        parts.append(page.extract_text() or "")
        if sum(map(len, parts)) > 7500:
            sys.exit(2)
    sys.stdout.buffer.write("\n".join(parts).encode("utf-8"))
