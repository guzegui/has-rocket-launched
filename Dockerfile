FROM python:3.12-slim

WORKDIR /app

# 1) deps
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 2) code
COPY src ./src

# make src importable
ENV PYTHONPATH=/app/src
ENV PYTHONUNBUFFERED=1

# run the bot
CMD ["python", "-m", "rocketbot"]
