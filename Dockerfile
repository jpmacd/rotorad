FROM python:3.12.9-slim-bullseye

WORKDIR /app
ENV PYTHONUNBUFFERED 1


COPY pyproject.toml .

COPY manage.py .
COPY ./rotorad/ /app/rotorad/

RUN mkdir -p /var/log/rotorad/
RUN pip install poetry
RUN poetry config virtualenvs.create false
RUN poetry install --no-root
RUN which python

RUN apt-get update && apt-get install -y \
    cron nano logrotate\
    && rm -rf /var/lib/apt/lists/*

COPY /cron/rotate /etc/cron.d/rotate
COPY /logrotate/rotorad /etc/logrotate.d/rotorad
RUN chmod 0644 /etc/cron.d/rotate
RUN crontab /etc/cron.d/rotate
RUN find . -type d -name '__pycache__' -exec rm -r {} +


EXPOSE 8000/tcp

CMD ["/bin/bash", "-c", "sleep 15 && cron && python /app/manage.py migrate --no-input && python /app/manage.py rotate_passwords && gunicorn rotorad.wsgi:application --bind 0.0.0.0:8000 --workers 3 --log-level info"]
