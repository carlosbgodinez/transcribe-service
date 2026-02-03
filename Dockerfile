# Etapa 1: Builder con dependencias completas
FROM python:3.11 as builder

RUN apt-get update && apt-get install -y ffmpeg build-essential \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir torch==2.2.2
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Etapa 2: Imagen final ligera
FROM python:3.11-slim

RUN apt-get update && apt-get install -y ffmpeg \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY --from=builder /usr/local /usr/local
COPY . .

EXPOSE 8080

CMD ["functions-framework", "--target", "transcribe_http", "--port", "8080"]