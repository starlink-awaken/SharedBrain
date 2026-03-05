# =============================================================================
# Harness V2 Docker 镜像
# =============================================================================

FROM python:3.11-slim as builder

# 构建依赖
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    g++ \
    git \
    && rm -rf /var/lib/apt/lists/*

# Python 依赖
COPY requirements/core.txt /tmp/requirements-core.txt
COPY requirements/dev.txt /tmp/requirements-dev.txt

RUN pip install --no-cache-dir --user -r /tmp/requirements-core.txt

# =============================================================================
# 生产镜像
# =============================================================================
FROM python:3.11-slim as production

LABEL maintainer="sharedbrain@example.com"
LABEL version="2.0.0"
LABEL description="SharedBrain B-OS Harness V2"

# 系统依赖
RUN apt-get update && apt-get install -y --no-install-recommends \
    git \
    rsync \
    curl \
    sqlite3 \
    && rm -rf /var/lib/apt/lists/*

# 创建非特权用户
RUN groupadd -r harness && useradd -r -g harness -s /bin/bash -d /app harness

# 工作目录
WORKDIR /app

# 从 builder 复制 Python 包
COPY --from=builder /root/.local /home/harness/.local
ENV PATH=/home/harness/.local/bin:$PATH

# 复制项目代码
COPY --chown=harness:harness nucleus/ ./nucleus/
COPY --chown=harness:harness organs/ ./organs/
COPY --chown=harness:harness bin/ ./bin/
COPY --chown=harness:harness configs/ ./configs/
COPY --chown=harness:harness requirements/ ./requirements/

# 创建必要的目录
RUN mkdir -p /data/snapshots /data/models /app/logs && \
    chown -R harness:harness /data /app

# 设置环境变量
ENV PYTHONPATH=/app
ENV BOS_ROOT=/app
ENV HARNESS_VERSION=2.0.0
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# 切换到非特权用户
USER harness

# 健康检查
HEALTHCHECK --interval=30s --timeout=10s --start-period=40s --retries=3 \
    CMD python3 -c "from nucleus.Z_Microkernel.organs.harness_controller import get_harness_controller; hc = get_harness_controller(); print('OK' if hc.health_check()['status'] == 'healthy' else 'FAIL')" || exit 1

# 默认命令
CMD ["python3", "-m", "bin.bos_daemon.main"]
