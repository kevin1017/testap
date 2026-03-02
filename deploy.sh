#!/bin/bash
set -e

echo "=== 企业级服务测试平台 一键部署 ==="
echo ""

# Check Docker
if ! command -v docker &> /dev/null; then
    echo "Error: Docker is not installed."
    exit 1
fi

if ! command -v docker-compose &> /dev/null && ! docker compose version &> /dev/null; then
    echo "Error: docker-compose is not installed."
    exit 1
fi

echo "Building containers..."
docker-compose build

echo "Starting services..."
docker-compose up -d

echo ""
echo "部署完成！"
echo "前端: http://localhost:3000"
echo "后端API: http://localhost:8000"
echo "API文档: http://localhost:8000/docs"
echo ""
echo "默认管理员账号: admin / admin123"
