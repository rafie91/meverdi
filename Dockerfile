FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt && useradd --system --create-home meverdi
COPY --chown=meverdi:meverdi . /app/
RUN mkdir -p /app/staticfiles && chown meverdi:meverdi /app/staticfiles
USER meverdi
EXPOSE 8000
CMD ["gunicorn","meverdi.wsgi:application","--bind","0.0.0.0:8000","--workers","2","--access-logfile","-","--error-logfile","-"]
