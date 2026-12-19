FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt tzdata
COPY . .
RUN mkdir -p /data
ENV DATABASE_PATH=/data/paintswirl.sqlite3
ENV PYTHONUNBUFFERED=1
CMD ["python", "bot.py"]
