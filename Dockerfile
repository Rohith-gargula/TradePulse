FROM python:3.12-slim
WORKDIR /app
COPY requirements-postgres.txt .
RUN pip install --no-cache-dir -r requirements-postgres.txt
COPY . .
CMD ["python", "-m", "tradepulse.pipeline", "--fetch", "--postgres"]
