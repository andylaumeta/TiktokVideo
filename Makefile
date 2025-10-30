.PHONY: help install dev build up down logs clean

help:
	@echo "TikTok Video Generator - 可用命令:"
	@echo "  make install    - 安装依赖"
	@echo "  make dev        - 启动开发环境"
	@echo "  make build      - 构建 Docker 镜像"
	@echo "  make up         - 启动所有服务"
	@echo "  make down       - 停止所有服务"
	@echo "  make logs       - 查看日志"
	@echo "  make clean      - 清理临时文件"

install:
	@echo "安装后端依赖..."
	cd backend && pip install -r requirements.txt
	@echo "安装前端依赖..."
	cd frontend && npm install

dev:
	docker-compose up -d

build:
	docker-compose build

up:
	docker-compose up -d
	@echo "服务已启动:"
	@echo "  - 前端: http://localhost:5173"
	@echo "  - 后端 API: http://localhost:8000"
	@echo "  - API 文档: http://localhost:8000/docs"
	@echo "  - Flower (任务监控): http://localhost:5555"

down:
	docker-compose down

logs:
	docker-compose logs -f

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type d -name "*.egg-info" -exec rm -rf {} +
	find . -type d -name ".pytest_cache" -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.pyo" -delete
	rm -rf backend/dist backend/build
	rm -rf frontend/dist frontend/node_modules/.vite

