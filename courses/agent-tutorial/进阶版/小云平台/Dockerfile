FROM python:3.12-slim

WORKDIR /app
COPY . /app

# SQLite database lives in a mounted volume in docker-compose.
RUN mkdir -p /data

EXPOSE 9100 9200 9300
CMD ["python3", "platform.py", "--db", "/data/xiaoyun.db"]
