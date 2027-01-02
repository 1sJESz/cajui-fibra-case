FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
ENV CAJUI_DB_PATH=/tmp/cajui_qa_portal.db
ENV PYTHONUNBUFFERED=1
ENV MALLOC_ARENA_MAX=2
EXPOSE 8500
CMD ["sh", "-c", "python cajui_fibra_fase1/cx-quality-analytics/src/portal_monitoria_app.py --host 0.0.0.0 --port ${PORT:-8500}"]
