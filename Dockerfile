# Operational SZL Atlas Space — stdlib Python transport, no Node runtime.
# GCR pin: HF builders fail public.ecr.aws with exit 128. Anatomy already runs this FROM.
# Dockerfile-derived Hub payload: server.py + gateway.py + Atlas/Launchpad HTML + README.
# Digest-pinned OCI index for python:3.15-slim (3.15.1-slim-trixie, linux/amd64 included),
# read from mirror.gcr.io on 2026-10-28; its patchlevel.h declares PY_RELEASE_LEVEL_FINAL.
# Dependabot (docker ecosystem, directory "/") keeps the tag and digest moving together.
FROM mirror.gcr.io/library/python:3.15-slim@sha256:08a4c22c92b79ec821a7ad49768480039ee5b7accac3955228e75366e30abc8e

WORKDIR /app
ENV HOST=0.0.0.0
ENV PORT=7860
ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1

# Shared source-of-truth for the second brain, Anatomy, formula wiring, receipts,
# consensus, restraint and governance modules. Exact Git SHAs are intentionally pinned,
# and each source archive is also verified by its SHA-256 before installation.
ARG SUBSTRATE_REVISION=ad2e04374717ef79dbf7dbb91aea5a8480ed10c3
ARG SUBSTRATE_ARCHIVE_SHA256=bbecf44c25f63047fc4a725ec1bf9aa6f2fe833d1e65d522eb1dbc0716370f07
ARG YARQA_REVISION=a5e74026ee0c24f45a0b0405ee849720ca520302
ARG YARQA_ARCHIVE_SHA256=8aa133830078eb519d0806ce197ec45d62f19fe363ac5d1d968a65705c315483
ARG NUMPY_VERSION=2.5.2
ENV SZL_YARQA_SHA=${YARQA_REVISION}
RUN python -m pip install --no-cache-dir \
      "https://github.com/szl-holdings/szl-substrate/archive/${SUBSTRATE_REVISION}.tar.gz#sha256=${SUBSTRATE_ARCHIVE_SHA256}" \
      "numpy==${NUMPY_VERSION}" \
      "https://github.com/szl-holdings/yarqa/archive/${YARQA_REVISION}.tar.gz#sha256=${YARQA_ARCHIVE_SHA256}" \
    && python -I -c "import yarqa; assert yarqa.__version__ == '0.5.0'"

COPY requirements-public-demos.txt ./requirements-public-demos.txt
RUN python -m pip install --no-cache-dir --require-hashes --only-binary=:all: -r requirements-public-demos.txt \
    && python -I -c "from importlib.metadata import version; assert version('szl-retrieval-bench') == '0.3.1'; assert version('szl-guardrail-receipt') == '0.1.2'"

COPY server.py ./server.py
COPY atlas_energy.py ./atlas_energy.py
COPY gateway.py ./gateway.py
COPY launchpad_views.py ./launchpad_views.py
COPY demo_adapters.py ./demo_adapters.py
COPY visitor_views.py ./visitor_views.py
COPY demo_data ./demo_data
COPY boop_demo ./boop_demo
COPY space/boop.html ./boop.html
COPY space/index.html ./index.html
COPY space/launchpad.html ./launchpad.html
COPY space/szl-holo-v2.css ./szl-holo-v2.css
COPY space/szl-holo-v2.js ./szl-holo-v2.js
COPY space/atlas.css ./atlas.css
COPY space/launchpad.css ./launchpad.css
COPY space/atlas-demos.css ./atlas-demos.css
COPY space/szl-tokens.css ./szl-tokens.css
COPY space/szl-orbit-icon.svg ./szl-orbit-icon.svg
COPY space/szl-orbit-holo.svg ./szl-orbit-holo.svg
COPY space/szl-brand-SOURCE.json ./szl-brand-SOURCE.json
COPY space/szl-brand-PROJECTION.json ./szl-brand-PROJECTION.json

EXPOSE 7860
HEALTHCHECK --interval=30s --timeout=5s --start-period=20s --retries=5 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:7860/healthz', timeout=4)"

CMD ["python", "-u", "gateway.py"]
