FROM python:3.9-slim
WORKDIR /app
RUN apt-get update && apt-get install -y \
    build-essential \
    libmariadb-dev \
    pkg-config \
    && rm -rf /var/lib/apt/lists/*
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
# Forzamos el puerto 7501 aquí
CMD ["streamlit", "run", "hub/main.py", "--server.port=7501", "--server.address=0.0.0.0"]
