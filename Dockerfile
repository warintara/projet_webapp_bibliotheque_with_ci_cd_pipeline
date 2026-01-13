FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY mySearchEngine/ ./mySearchEngine/
COPY frontend/ ./frontend/

EXPOSE 8000
ENV CI_MODE=true

CMD ["python", "-m", "uvicorn", "mySearchEngine.app:app", "--host", "0.0.0.0", "--port", "8000"]
