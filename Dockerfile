FROM python:3.11-slim

WORKDIR /app

ENV PYTHONUNBUFFERED=1

COPY pyproject.toml ./
COPY qq_mail_mcp ./qq_mail_mcp

RUN pip install --no-cache-dir pip -q && pip install --no-cache-dir -e .

CMD ["python", "-m", "qq_mail_mcp"]
