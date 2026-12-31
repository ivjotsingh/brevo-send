FROM python:3.12-slim

RUN apt-get update \
    && apt-get install -y --no-install-recommends ca-certificates openssl \
    && rm -rf /var/lib/apt/lists/*

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# Only the files needed at runtime. Credentials are never baked into the image.
RUN groupadd --gid 10001 marketing \
    && useradd --uid 10001 --gid 10001 --create-home marketing

COPY --chown=10001:10001 marketing_worker.py send_campaign.py send_test.py ab_variants.py ./
COPY --chown=10001:10001 email-mocks/ab-variants/ ./email-mocks/ab-variants/

USER marketing

ENTRYPOINT ["python3", "marketing_worker.py"]
CMD ["--status"]
