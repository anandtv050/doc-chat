# The whole app in one image: the built web app, the API and the local embedding model.
FROM node:22-slim AS web
WORKDIR /web
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci
COPY frontend/ ./
RUN npm run build

FROM python:3.14-slim
# MALLOC_ARENA_MAX: fewer memory pools for the threads, which matters on a 512 MB server.
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 MALLOC_ARENA_MAX=2 \
    FASTEMBED_CACHE_PATH=/opt/models/fastembed TIKTOKEN_CACHE_DIR=/opt/models/tiktoken
WORKDIR /srv
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt
# Download the models while building, so starting up needs no download.
RUN python -c "from fastembed import TextEmbedding; TextEmbedding('BAAI/bge-small-en-v1.5'); \
import tiktoken; tiktoken.get_encoding('cl100k_base')" && chmod -R a+rX /opt/models
ENV HF_HUB_OFFLINE=1
COPY app/ app/
COPY pipeline/ pipeline/
COPY --from=web /web/dist frontend/dist
# data/uploads is used only when R2 is not set up.
RUN useradd --create-home docchat && mkdir -p data/uploads && chown docchat data/uploads
USER docchat
EXPOSE 8000
# Render sets PORT. One worker: the model is held once, and rate limits are counted in the process.
CMD ["sh", "-c", "exec uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000} --workers 1 --proxy-headers --forwarded-allow-ips '*'"]
