# ----------------------------
# 1) Builder : installe Python + deps
# ----------------------------
FROM python:3.12-slim

WORKDIR /app

# Installer dépendances système
RUN apt-get update && apt-get install -y build-essential

# Copier requirements
COPY requirements.txt .

# Installer dépendances Python
RUN pip install --upgrade pip && pip install -r requirements.txt

# ----------------------------
# 2) Production image
# ----------------------------
FROM python:3.12-slim

WORKDIR /app

# Copier application, backend et frontend
COPY mySearchEngine/ ./mySearchEngine/
COPY frontend/ ./frontend/
COPY --from=builder /usr/local/lib/python3.12 /usr/local/lib/python3.12

# Variable CI pour éviter chargement JSON en mode image
ENV CI_MODE=true

# Exposer le port
EXPOSE 8000

# Lancer FastAPI avec uvicorn
CMD ["uvicorn", "mySearchEngine.app:app", "--host", "0.0.0.0", "--port", "8000"]
