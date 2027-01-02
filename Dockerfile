FROM python:3.12-slim
WORKDIR /app
RUN addgroup --system cajui && adduser --system --ingroup cajui --home /home/cajui cajui
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY --chown=cajui:cajui . .
ENV CAJUI_DB_PATH=/tmp/cajui_qa_portal.db
ENV PYTHONUNBUFFERED=1
ENV MALLOC_ARENA_MAX=2
USER cajui
EXPOSE 8500
HEALTHCHECK --interval=30s --timeout=5s --start-period=20s --retries=3 \
  CMD python -c "import os, urllib.request; p=os.environ.get('PORT','8500'); urllib.request.urlopen(f'http://127.0.0.1:{p}/api/health', timeout=3)" || exit 1
CMD ["sh", "-c", "python cajui_fibra_fase1/cx-quality-analytics/src/portal_monitoria_app.py --host 0.0.0.0 --port ${PORT:-8500}"]
