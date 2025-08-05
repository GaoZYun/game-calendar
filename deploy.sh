#!/bin/bash

# 游戏日历部署脚本

set -e

echo "🎮 游戏发售日历部署脚本"
echo "=========================="

# 检查Docker是否安装
if ! command -v docker &> /dev/null; then
    echo "❌ Docker未安装，请先安装Docker"
    exit 1
fi

# 检查Docker Compose（支持新旧版本）
DOCKER_COMPOSE_CMD=""
if command -v docker-compose &> /dev/null; then
    DOCKER_COMPOSE_CMD="docker-compose"
elif docker compose version &> /dev/null; then
    DOCKER_COMPOSE_CMD="docker compose"
else
    echo "❌ Docker Compose未安装，请先安装Docker Compose"
    exit 1
fi

echo "✅ 使用 Docker Compose 命令: $DOCKER_COMPOSE_CMD"

# 创建必要的目录
mkdir -p data logs

# 检查是否需要构建镜像
if [[ "$1" == "--build" ]] || [[ "$1" == "-b" ]]; then
    echo "🔨 构建Docker镜像..."
    $DOCKER_COMPOSE_CMD build --no-cache
fi

# 停止现有服务
echo "🛑 停止现有服务..."
$DOCKER_COMPOSE_CMD down

# 启动服务
echo "🚀 启动服务..."
if [[ "$1" == "--prod" ]] || [[ "$1" == "-p" ]]; then
    echo "📦 生产环境模式（包含Nginx）"
    $DOCKER_COMPOSE_CMD --profile production up -d
else
    echo "🔧 开发环境模式"
    $DOCKER_COMPOSE_CMD up -d
fi

# 等待服务启动
echo "⏳ 等待服务启动..."
sleep 10

# 检查服务状态
echo "🔍 检查服务状态..."
if curl -f http://localhost:5000/api/status > /dev/null 2>&1; then
    echo "✅ 服务启动成功！"
    echo ""
    echo "📱 访问地址："
    echo "   - 主页: http://localhost:5000"
    echo "   - 完整日历: http://localhost:5000/calendar.ics"
    echo "   - 近期游戏: http://localhost:5000/upcoming.ics"
    echo "   - API状态: http://localhost:5000/api/status"
    
    if [[ "$1" == "--prod" ]] || [[ "$1" == "-p" ]]; then
        echo "   - Nginx代理: http://localhost"
    fi
else
    echo "❌ 服务启动失败，请检查日志："
    echo "   $DOCKER_COMPOSE_CMD logs"
    exit 1
fi

echo ""
echo "📋 常用命令："
echo "   查看日志: $DOCKER_COMPOSE_CMD logs -f"
echo "   重启服务: $DOCKER_COMPOSE_CMD restart"
echo "   停止服务: $DOCKER_COMPOSE_CMD down"
echo "   更新数据: curl -X POST http://localhost:5000/api/update"