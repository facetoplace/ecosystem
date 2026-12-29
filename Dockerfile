FROM python:3.12-slim
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir --disable-pip-version-check -r requirements.txt
COPY ecosystem/ ecosystem/
COPY config/ecosystem-contributions.json config/
USER 65532:65532
CMD ["python", "-m", "ecosystem"]
