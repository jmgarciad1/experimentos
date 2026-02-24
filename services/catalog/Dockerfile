FROM python:3.11-slim
WORKDIR /app

# Install system build deps needed by some packages
RUN apt-get update \
	&& apt-get install -y --no-install-recommends \
		build-essential \
		gcc \
		g++ \
		libpq-dev \
		libzmq3-dev \
		pkg-config \
		libffi-dev \
		python3-dev \
	&& rm -rf /var/lib/apt/lists/*

COPY requirements-prod.txt /app/
RUN pip install --upgrade pip setuptools wheel
RUN pip install --no-cache-dir -r requirements-prod.txt

COPY . /app

EXPOSE 8000

CMD ["python", "run_app.py"]
