FROM python:3.11.6-slim

WORKDIR /usr/src/app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app.py .

# CI가 커밋 SHA를 넣어 준다 (화면·/api/health에 표시)
ARG APP_VERSION=dev
ENV APP_VERSION=${APP_VERSION}

EXPOSE 5000

# worker 1개 + 스레드 4개: Prometheus 지표가 worker별로 갈라지지 않게 한다
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "1", "--threads", "4", "--access-logfile", "-", "app:app"]
