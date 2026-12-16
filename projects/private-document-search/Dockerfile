FROM python:3.12-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
RUN mkdir -p /data

ENV KNOWLEDGE_DATABASE_PATH=/data/knowledge_base.sqlite3
EXPOSE 8000 8501

CMD ["streamlit", "run", "app.py", "--server.address=0.0.0.0"]
