FROM python:3.11-slim

WORKDIR /app

COPY pyproject.toml ./
COPY requirements.txt ./
COPY requirements-dev.txt ./
COPY tox.ini ./

RUN pip install --no-cache-dir -r requirements.txt
RUN pip install --no-cache-dir -r requirements-dev.txt
RUN pip install --no-cache-dir --no-build-isolation -e .

COPY src ./src
COPY tests ./tests

ENV PYTHONPATH=/app/src

ENTRYPOINT ["python", "-m", "bank_settlement.main"]