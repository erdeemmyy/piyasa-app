FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY phantom_direction ./phantom_direction
COPY api ./api
COPY data ./data
ENV PF_DATA_DIR=/app/data PF_AUTO_REFRESH_H=12
EXPOSE 8000
CMD ["uvicorn", "api.server:app", "--host", "0.0.0.0", "--port", "8000"]
