FROM node:24-bookworm-slim AS ui
WORKDIR /ui
COPY frontend/package*.json ./
RUN npm ci
COPY frontend/ .
ENV VITE_MONITOR_URL=/api/v1/dashboard VITE_CHECK_INTERVAL_URL=/api/v1/settings/check-interval
RUN npm run build

FROM python:3.12-slim
WORKDIR /srv
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app/ app/
COPY tests/ tests/
COPY --from=ui /ui/dist frontend/dist
USER 10001
CMD ["python", "-m", "uvicorn", "app.panel:app", "--host", "0.0.0.0", "--port", "8000"]

# CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]