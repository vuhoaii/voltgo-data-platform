FROM python:3.12-slim
WORKDIR /app
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
COPY requirements.txt .
RUN python -m pip install --no-cache-dir -r requirements.txt
COPY generate.py run.py schedule_daily.py ./
COPY pipeline/ pipeline/
COPY sql/ sql/
COPY tests/ tests/
COPY ops/register_debezium.py ops/
CMD ["python","run.py","--pg","--s3","--days","3"]
