FROM python:3.12-slim

WORKDIR /app
COPY index.html README.md CITATION.cff LICENSE-CODE LICENSE-DATA PUBLIC-VS-PRIVATE-MANIFEST.md AUDIT-REPORT.md ./
COPY docs/ ./docs/
COPY data/ ./data/
COPY figures/ ./figures/
COPY models/ ./models/
COPY scripts/ ./scripts/
COPY deploy/azure/server.py ./server.py

ENV PORT=8080
ENV PUBLIC_ATLAS_ROOT=/app
EXPOSE 8080

HEALTHCHECK --interval=30s --timeout=5s --retries=3 \
  CMD python3 -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8080/health')"

CMD ["python3", "server.py"]
