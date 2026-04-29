#!/bin/bash
# =============================================================================
# Harness V2 部署脚本
# =============================================================================

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "${SCRIPT_DIR}/../.." && pwd)"

# 默认配置
DEPLOY_MODE="docker-compose"  # docker-compose | k8s
ENVIRONMENT="production"
VERSION="2.0.0"
NAMESPACE="harness-v2"

# 颜色输出
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# 日志函数
log_info() { echo -e "${BLUE}[INFO]${NC} $1"; }
log_success() { echo -e "${GREEN}[SUCCESS]${NC} $1"; }
log_warn() { echo -e "${YELLOW}[WARN]${NC} $1"; }
log_error() { echo -e "${RED}[ERROR]${NC} $1"; }

# 显示帮助
show_help() {
    cat << EOF
Harness V2 部署脚本

用法: $0 [选项]

选项:
    -m, --mode          部署模式: docker-compose (默认) | k8s
    -e, --environment   环境: development | staging | production
    -v, --version       版本号 (默认: 2.0.0)
    -n, --namespace     K8s 命名空间 (默认: harness-v2)
    -b, --build         构建镜像
    -d, --delete        删除部署
    -r, --rollback      回滚到指定版本 (如: $0 --rollback v1.2.3)
    -h, --help          显示帮助

示例:
    $0 -m docker-compose -e production
    $0 -m k8s -e production -b
    $0 -m k8s -d

EOF
}

# 解析参数
while [[ $# -gt 0 ]]; do
    case $1 in
        -m|--mode)
            DEPLOY_MODE="$2"
            shift 2
            ;;
        -e|--environment)
            ENVIRONMENT="$2"
            shift 2
            ;;
        -v|--version)
            VERSION="$2"
            shift 2
            ;;
        -n|--namespace)
            NAMESPACE="$2"
            shift 2
            ;;
        -b|--build)
            BUILD_IMAGE=true
            shift
            ;;
        -d|--delete)
            DELETE_DEPLOY=true
            shift
            ;;
        -r|--rollback)
            ROLLBACK_VERSION="$2"
            shift 2
            ;;
        -h|--help)
            show_help
            exit 0
            ;;
        *)
            log_error "未知选项: $1"
            show_help
            exit 1
            ;;
    esac
done

# 检查依赖
check_dependencies() {
    log_info "检查依赖..."

    if [[ "$DEPLOY_MODE" == "docker-compose" ]]; then
        if ! command -v docker &> /dev/null; then
            log_error "Docker 未安装"
            exit 1
        fi
        if ! command -v docker-compose &> /dev/null; then
            log_error "Docker Compose 未安装"
            exit 1
        fi
    elif [[ "$DEPLOY_MODE" == "k8s" ]]; then
        if ! command -v kubectl &> /dev/null; then
            log_error "kubectl 未安装"
            exit 1
        fi
        if ! kubectl cluster-info &> /dev/null; then
            log_error "无法连接到 Kubernetes 集群"
            exit 1
        fi
    fi

    log_success "依赖检查通过"
}

# 构建镜像
build_image() {
    log_info "构建 Docker 镜像..."

    cd "${PROJECT_ROOT}"

    docker build \
        -f deployments/harness-v2/Dockerfile \
        -t sharedbrain/harness:${VERSION} \
        -t sharedbrain/harness:latest \
        .

    log_success "镜像构建完成: sharedbrain/harness:${VERSION}"
}

# Docker Compose 部署
deploy_docker_compose() {
    log_info "使用 Docker Compose 部署..."

    cd "${SCRIPT_DIR}"

    if [[ "$DELETE_DEPLOY" == true ]]; then
        log_warn "删除现有部署..."
        docker-compose down
        log_success "部署已删除"
        return
    fi

    # 启动服务
    docker-compose up -d

    # 等待服务就绪
    log_info "等待服务就绪..."
    sleep 10

    # 健康检查
    if docker-compose ps | grep -q "healthy"; then
        log_success "部署成功!"
        echo ""
        echo "服务地址:"
        echo "  - Harness API:    http://localhost:7420"
        echo "  - Prometheus:     http://localhost:9091"
        echo "  - Grafana:        http://localhost:3000 (admin/admin)"
        echo "  - Ollama:         http://localhost:11434"
    else
        log_warn "服务可能未完全就绪，请检查日志:"
        echo "  docker-compose logs -f"
    fi
}

# K8s 部署
deploy_k8s() {
    log_info "使用 Kubernetes 部署..."

    cd "${SCRIPT_DIR}/k8s"

    if [[ "$DELETE_DEPLOY" == true ]]; then
        log_warn "删除现有部署..."
        kubectl delete -f . --ignore-not-found=true
        log_success "部署已删除"
        return
    fi

    # 创建命名空间
    kubectl apply -f namespace.yml

    # 应用配置
    kubectl apply -f configmap.yml
    kubectl apply -f pvc.yml
    kubectl apply -f deployment.yml
    kubectl apply -f service.yml
    kubectl apply -f hpa.yml

    # 等待部署就绪
    log_info "等待部署就绪..."
    kubectl rollout status docs/deployment/harness-v2 -n ${NAMESPACE} --timeout=300s

    log_success "部署成功!"
    echo ""
    echo "查看状态:"
    echo "  kubectl get pods -n ${NAMESPACE}"
    echo "  kubectl get svc -n ${NAMESPACE}"
    echo "  kubectl get hpa -n ${NAMESPACE}"
    echo ""
    echo "访问服务:"
    echo "  kubectl port-forward svc/harness-v2 7420:7420 -n ${NAMESPACE}"
}

# Docker Compose 回滚
rollback_docker_compose() {
    if [[ -z "$ROLLBACK_VERSION" ]]; then
        log_error "回滚需要指定版本: $0 --rollback <version>"
        exit 1
    fi
    log_info "使用 Docker Compose 回滚到版本: ${ROLLBACK_VERSION}"
    cd "${SCRIPT_DIR}"
    log_info "拉取镜像 sharedbrain/harness:${ROLLBACK_VERSION}..."
    docker pull "sharedbrain/harness:${ROLLBACK_VERSION}"
    docker tag "sharedbrain/harness:${ROLLBACK_VERSION}" sharedbrain/harness:latest
    log_info "重启服务..."
    docker-compose pull
    docker-compose up -d
    log_success "回滚完成 (版本: ${ROLLBACK_VERSION})"
}

# K8s 回滚
rollback_k8s() {
    log_info "使用 Kubernetes 回滚 docs/deployment/harness-v2..."
    cd "${SCRIPT_DIR}/k8s"
    kubectl get namespace "${NAMESPACE}" &>/dev/null || kubectl create namespace "${NAMESPACE}"
    kubectl rollout undo docs/deployment/harness-v2 -n "${NAMESPACE}"
    log_info "等待回滚完成..."
    kubectl rollout status docs/deployment/harness-v2 -n "${NAMESPACE}" --timeout=300s
    log_success "回滚完成"
}

# 主函数
main() {
    log_info "Harness V2 部署脚本"
    log_info "模式: ${DEPLOY_MODE}, 环境: ${ENVIRONMENT}, 版本: ${VERSION}"
    echo ""

    check_dependencies

    if [[ -n "$ROLLBACK_VERSION" ]]; then
        case "$DEPLOY_MODE" in
            docker-compose)
                rollback_docker_compose
                ;;
            k8s|kubernetes)
                rollback_k8s
                ;;
            *)
                log_error "未知的部署模式: ${DEPLOY_MODE}"
                exit 1
                ;;
        esac
        return
    fi

    if [[ "$BUILD_IMAGE" == true ]]; then
        build_image
    fi

    case "$DEPLOY_MODE" in
        docker-compose)
            deploy_docker_compose
            ;;
        k8s|kubernetes)
            deploy_k8s
            ;;
        *)
            log_error "未知的部署模式: ${DEPLOY_MODE}"
            exit 1
            ;;
    esac
}

# 运行主函数
main
