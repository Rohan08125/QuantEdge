FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
RUN apt-get update && apt-get install -y --no-install-recommends libgomp1 && rm -rf /var/lib/apt/lists/*
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt && pip check
RUN useradd --create-home researcher && chown researcher /app
COPY . .
USER researcher
EXPOSE 8000 8501
CMD ["python","-m","streamlit","run","dashboard.py","--server.address=0.0.0.0","--server.headless=true"]
