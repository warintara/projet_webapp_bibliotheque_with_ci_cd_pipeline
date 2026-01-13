# Étape 1 : builder
FROM python:3.12-slim AS builder

WORKDIR /app

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

# Étape 2 : image finale
FROM python:3.12-slim

WORKDIR /app

COPY mySearchEngine/ ./mySearchEngine/
COPY frontend/ ./frontend/

# Copier les libs installées du builder
COPY --from=builder /usr/local/lib/python3.12 /usr/local/lib/python3.12

EXPOSE 8000

ENV CI_MODE=true

CMD ["python", "-m", "uvicorn", "mySearchEngine.app:app", "--host", "0.0.0.0", "--port", "8000"]

