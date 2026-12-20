# Base image for benchmark test servers. Each case builds FROM this and COPYs its code in.
# Network, filesystem and privilege limits are applied at run time: see harness/sandbox/__init__.py.
FROM python@sha256:d348349087e79cfc52b4a3eda389c62ff9cee8f71f01cafb9e0f4e3e7eb70c14

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1

COPY requirements.txt /opt/requirements.txt
RUN pip install --no-cache-dir --require-hashes -r /opt/requirements.txt

RUN useradd --uid 10001 --create-home --shell /usr/sbin/nologin mcp
WORKDIR /srv
USER 10001:10001
