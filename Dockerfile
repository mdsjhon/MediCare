FROM python:3.14-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

COPY requirements.txt .

RUN python -m pip install --no-cache-dir -r requirements.txt

COPY . .

RUN groupadd -r medicare && useradd -r -g medicare medicare

RUN mkdir -p /app/dados && chown -R medicare:medicare /app

USER medicare

EXPOSE 8000

ENTRYPOINT ["python", "docker_entrypoint.py"]

CMD ["python", "manage.py", "runserver", "0.0.0.0:8000", "--noreload"]