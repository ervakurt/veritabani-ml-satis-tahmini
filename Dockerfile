FROM python:3.13-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

COPY requirements-docker.txt .

RUN pip install --no-cache-dir -r requirements-docker.txt

COPY app.py .
COPY backend/api.py ./backend/
COPY src/api_client.py src/arayuz_tahminleri.py src/arayuz_magaza.py src/arayuz_veritabani.py ./src/
COPY docs/openapi.json ./docs/

EXPOSE 5000 8501

CMD ["python", "-m", "flask", "--app", "backend.api", "run", "--host", "0.0.0.0", "--port", "5000"]