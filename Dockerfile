FROM python:3.12-slim AS builder

WORKDIR /app

RUN pip install --no-cache-dir poetry-core

COPY pyproject.toml README.md ./
COPY src/ src/

RUN pip install --no-cache-dir .

FROM python:3.12-slim

WORKDIR /app

COPY --from=builder /usr/local/lib/python3.12/site-packages /usr/local/lib/python3.12/site-packages
COPY --from=builder /usr/local/bin/uvicorn /usr/local/bin/uvicorn

COPY src/ src/
COPY data/faiss_index/ data/faiss_index/

ENV PYTHONPATH=/app/src
ENV PYTHONUNBUFFERED=1

EXPOSE 8080

CMD ["uvicorn", "teilur.main:app", "--host", "0.0.0.0", "--port", "8080"]
