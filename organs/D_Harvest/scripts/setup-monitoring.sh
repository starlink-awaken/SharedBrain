#!/bin/bash
# =============================================================================
# D-Harvest 监控设置脚本
# =============================================================================
# 用途：一键设置 Prometheus + Grafana 监控环境
# 使用：./organs/D_Harvest/scripts/setup-monitoring.sh [docker-compose|kubernetes]
# =============================================================================

set -e

# 颜色输出
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# 日志函数
log_info() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

log_warn() {
    echo -e "${YELLOW}[WARN]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# 检查依赖
check_dependencies() {
    local mode=$1

    log_info "检查依赖..."

    if [[ "$mode" == "docker-compose" ]]; then
        if ! command -v docker &> /dev/null; then
            log_error "Docker 未安装"
            exit 1
        fi

        if ! command -v docker-compose &> /dev/null && ! docker compose version &> /dev/null; then
            log_error "Docker Compose 未安装"
            exit 1
        fi
    elif [[ "$mode" == "kubernetes" ]]; then
        if ! command -v kubectl &> /dev/null; then
            log_error "kubectl 未安装"
            exit 1
        fi

        if ! kubectl cluster-info &> /dev/null; then
            log_error "无法连接到 Kubernetes 集群"
            exit 1
        fi
    fi

    log_info "依赖检查通过 ✓"
}

# 设置 Docker Compose 环境
setup_docker_compose() {
    log_info "设置 Docker Compose 监控环境..."

    # 创建必要的目录
    mkdir -p organs/D_Harvest/monitoring/grafana/dashboards
    mkdir -p organs/D_Harvest/monitoring/grafana/datasources

    # 复制配置文件
    log_info "配置 Prometheus..."
    # 配置文件已在 git 中，无需额外操作

    # 启动服务
    log_info "启动监控服务..."
    docker-compose up -d prometheus grafana

    # 等待服务就绪
    log_info "等待服务启动..."
    sleep 10

    # 检查服务状态
    if docker-compose ps | grep -q "Up"; then
        log_info "监控服务启动成功 ✓"
        echo ""
        echo "=========================================="
        echo "  监控服务已启动"
        echo "=========================================="
        echo "  Prometheus: http://localhost:9090"
        echo "  Grafana:    http://localhost:3000"
        echo "  用户名:     admin"
        echo "  密码:       admin"
        echo "=========================================="
    else
        log_error "监控服务启动失败"
        docker-compose logs
        exit 1
    fi
}

# 设置 Kubernetes 环境
setup_kubernetes() {
    log_info "设置 Kubernetes 监控环境..."

    # 检查 Prometheus Operator
    if ! kubectl get namespace monitoring &> /dev/null; then
        log_warn "Prometheus Operator 未安装，正在安装..."
        kubectl create namespace monitoring
        # 这里可以添加 Prometheus Operator 安装命令
        log_warn "请手动安装 Prometheus Operator"
        log_info "参考: https://prometheus-operator.dev/docs/operator/installation/"
    fi

    # 创建 namespace
    log_info "创建 SharedBrain namespace..."
    kubectl create namespace sharedbrain --dry-run=client -o yaml | kubectl apply -f -

    # 部署配置
    log_info "部署 D-Harvest 监控配置..."
    kubectl apply -f organs/D_Harvest/deployments/kubernetes/

    # 等待 Pod 就绪
    log_info "等待 Pod 就绪..."
    kubectl wait --for=condition=ready pod -l app=sharedbrain -n sharedbrain --timeout=300s || true

    # 检查状态
    if kubectl get pods -n sharedbrain | grep -q "Running"; then
        log_info "Kubernetes 监控部署成功 ✓"
        echo ""
        echo "=========================================="
        echo "  Kubernetes 监控已部署"
        echo "=========================================="
        echo "  Namespace:  sharedbrain"
        echo "  Pods:       kubectl get pods -n sharedbrain"
        echo "  Services:   kubectl get svc -n sharedbrain"
        echo ""
        echo "  端口转发示例:"
        echo "  kubectl port-forward -n sharedbrain svc/prometheus 9090:9090"
        echo "  kubectl port-forward -n sharedbrain svc/grafana 3000:3000"
        echo "=========================================="
    else
        log_error "Kubernetes 监控部署失败"
        kubectl describe pods -n sharedbrain
        exit 1
    fi
}

# 验证监控
verify_monitoring() {
    local mode=$1

    log_info "验证监控配置..."

    if [[ "$mode" == "docker-compose" ]]; then
        # 检查 Prometheus
        if curl -s http://localhost:9090/-/healthy > /dev/null; then
            log_info "Prometheus 运行正常 ✓"
        else
            log_error "Prometheus 无法访问"
            exit 1
        fi

        # 检查 Grafana
        if curl -s http://localhost:3000/api/health > /dev/null; then
            log_info "Grafana 运行正常 ✓"
        else
            log_error "Grafana 无法访问"
            exit 1
        fi

    elif [[ "$mode" == "kubernetes" ]]; then
        # 检查 Pod 状态
        local ready_pods=$(kubectl get pods -n sharedbrain -l app=sharedbrain --no-headers | grep -c "Running" || true)
        local total_pods=$(kubectl get pods -n sharedbrain -l app=sharedbrain --no-headers | wc -l)

        if [[ "$ready_pods" -eq "$total_pods" ]] && [[ "$total_pods" -gt 0 ]]; then
            log_info "所有 Pod 运行正常 ($ready_pods/$total_pods) ✓"
        else
            log_warn "部分 Pod 未就绪 ($ready_pods/$total_pods)"
        fi
    fi
}

# 显示帮助
show_help() {
    cat << EOF
D-Harvest 监控设置脚本

用法:
  $0 [docker-compose|kubernetes]

选项:
  docker-compose    设置 Docker Compose 监控环境（本地开发）
  kubernetes        设置 Kubernetes 监控环境（生产环境）

示例:
  $0 docker-compose
  $0 kubernetes

EOF
}

# 主函数
main() {
    local mode=$1

    # 检查参数
    if [[ -z "$mode" ]]; then
        show_help
        exit 1
    fi

    if [[ "$mode" != "docker-compose" ]] && [[ "$mode" != "kubernetes" ]]; then
        log_error "无效的模式: $mode"
        show_help
        exit 1
    fi

    echo "=========================================="
    echo "  D-Harvest 监控设置"
    echo "  模式: $mode"
    echo "=========================================="
    echo ""

    # 执行设置流程
    check_dependencies "$mode"

    if [[ "$mode" == "docker-compose" ]]; then
        setup_docker_compose
    elif [[ "$mode" == "kubernetes" ]]; then
        setup_kubernetes
    fi

    verify_monitoring "$mode"

    echo ""
    log_info "监控设置完成！"
    echo ""
    echo "下一步:"
    echo "  1. 访问 Grafana: http://localhost:3000"
    echo "  2. 登录 (admin/admin)"
    echo "  3. 查看 D-Harvest 仪表板"
    echo "  4. 阅读监控指南: organs/D_Harvest/docs/monitoring-guide.md"
    echo ""
}

# 执行主函数
main "$@"
