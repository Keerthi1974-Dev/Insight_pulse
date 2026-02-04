FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY insight_pulse insight_pulse
COPY ui ui

EXPOSE 8000

CMD ["uvicorn","insight_pulse.app.main:app","--host","0.0.0.0","--port","8000"]
