# The prebuilt image of the Hugging Face check jobs (docs/CLOUD_CHECKS.md "The prebuilt image"). It is built from a context that pipeline/ci_image.py writes
# from the commit: this file, the requirements files and setup-NN.sh = CI's own install commands (validate.yml) and `ci_setup` (.agent-team.yaml), run here
# as they are. So this file holds NO package list: add a package where CI gets it from, never here. RUNNER_APT and node are the constants of
# pipeline/cloudjobs/run_check.py (what a GitHub runner has preinstalled). Base: ubuntu 26.04, whose python3 (3.14) is the one the jobs use.
FROM ubuntu:26.04@sha256:a8417def3fc37c2d8cf513fe69ef871d415a45a27847779fae461c5047710edd
ARG RUNNER_APT
ARG NODE_URL
ARG NODE_SHA
ENV LANG=C.UTF-8
RUN apt-get update -qq && apt-get install -y -qq python3 $RUNNER_APT >/dev/null
RUN mkdir -p /opt/ys-ci && curl -fsSL --retry 3 --max-time 300 -o /tmp/node.tar.xz "$NODE_URL" && echo "$NODE_SHA  /tmp/node.tar.xz" | sha256sum -c - && tar -xJf /tmp/node.tar.xz -C /opt/ys-ci && rm /tmp/node.tar.xz
# the jobs run as `runner`, as CI does
RUN useradd -m -s /bin/bash runner && python3 -m venv /opt/ys-ci/venv
COPY . /opt/ys-ci/src/
# ci_setup downloads its .deb files into a folder under /tmp and pip keeps a cache: both are dropped in the same layer, and the venv changes owner there
# (a later `chown -R` would store every file twice)
RUN cd /opt/ys-ci/src && export PATH="/opt/ys-ci/venv/bin:$PATH" && for f in setup-*.sh; do bash -e "$f" || exit 1; done && chown -R runner:runner /opt/ys-ci/venv && rm -rf /tmp/* /root/.cache
# for the upload only, outside the venv the checks use
RUN python3 -m pip install -q --no-cache-dir --break-system-packages --target /opt/ys-ci/hub huggingface_hub
RUN cp /opt/ys-ci/src/inputs.sha256 /opt/ys-ci/inputs.sha256
