FROM python:3.12-slim

WORKDIR /app

# Install dependencies
COPY backend/requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r /app/requirements.txt

# Copy source code
COPY backend /app/backend
COPY mcp_server /app/mcp_server
COPY langgraph.json /app/langgraph.json

EXPOSE 8000

# Set environment variables
ENV PYTHONPATH=/app
ENV PORT=8000

CMD ["uvicorn", "backend.app.api:app", "--host", "0.0.0.0", "--port", "8000"]
