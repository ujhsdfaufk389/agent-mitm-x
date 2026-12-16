FROM node:24-alpine AS frontend-build
WORKDIR /app/frontend
COPY frontend/package*.json ./
RUN npm ci
COPY frontend/ ./
RUN npm run build

FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt
COPY agent_mitm_x/ ./agent_mitm_x/
COPY fixtures/ ./fixtures/
COPY --from=frontend-build /app/frontend/dist ./frontend/dist
RUN mkdir -p /app/data
ENV PYTHONUNBUFFERED=1
EXPOSE 8765
CMD ["uvicorn", "agent_mitm_x.api:app", "--host", "0.0.0.0", "--port", "8765"]
