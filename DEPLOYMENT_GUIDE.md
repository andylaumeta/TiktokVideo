# 🚀 TikTok 视频生成工具 - 部署指南

## 📦 项目已完成内容

✅ **完整的全栈应用已构建完成！**

### 已实现功能

1. **后端服务**
   - FastAPI RESTful API
   - 用户认证（JWT）
   - 文件上传
   - 4阶段AI视频生成流水线
   - 任务状态跟踪
   - 视频管理
   - 模板系统

2. **AI 服务集成**
   - 背景移除（Remove.bg + rembg本地备选）
   - 虚拟试穿（Google Imagen 3）
   - 视频生成（OpenAI Sora + Google Veo 3.1备选）
   - 视频后处理（FFmpeg）

3. **前端应用**
   - React + TypeScript
   - 拖拽上传界面
   - 模板选择
   - 实时进度追踪
   - 视频播放和下载

4. **数据库**
   - PostgreSQL (Supabase)
   - 完整的Schema设计
   - 5张核心表 + 视图 + 触发器

5. **部署配置**
   - Docker Compose
   - Nginx 反向代理
   - 生产环境配置

---

## 🏃 快速开始

### 前置要求

- Docker 和 Docker Compose
- 或者：
  - Node.js 20+
  - Python 3.11+
  - Redis
  - FFmpeg

### 1. 配置环境变量

```bash
# 复制环境变量模板
cp env.example .env

# 编辑 .env 文件，填入以下关键配置：
```

**必需配置**：

```env
# Supabase
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_KEY=your-supabase-anon-key
SUPABASE_SERVICE_KEY=your-supabase-service-key

# Redis
REDIS_URL=redis://localhost:6379/0

# AI 服务（至少配置一个）
OPENAI_API_KEY=sk-your-openai-key  # Sora
# 或
GOOGLE_CLOUD_PROJECT=your-gcp-project
GOOGLE_APPLICATION_CREDENTIALS=/path/to/key.json

# 背景移除
REMOVEBG_API_KEY=your-removebg-key

# 存储（选择一个）
# AWS S3
AWS_ACCESS_KEY_ID=your-key
AWS_SECRET_ACCESS_KEY=your-secret
S3_BUCKET_NAME=your-bucket

# 或阿里云 OSS
# OSS_ACCESS_KEY_ID=your-key
# OSS_ACCESS_KEY_SECRET=your-secret
# OSS_BUCKET_NAME=your-bucket

# 安全
JWT_SECRET_KEY=your-very-secret-key
```

### 2. 初始化数据库

在 Supabase 控制台中执行：

```bash
# 运行 SQL 脚本
cat database/schema.sql
```

然后在 Supabase SQL Editor 中粘贴并执行。

### 3. 使用 Docker 启动（推荐）

```bash
# 启动所有服务
make up

# 或手动
docker-compose up -d
```

服务启动后：
- 前端：http://localhost:5173
- 后端 API：http://localhost:8000
- API 文档：http://localhost:8000/docs
- Flower 监控：http://localhost:5555

### 4. 手动启动（开发环境）

**后端**：
```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload

# 另开终端启动 Celery
celery -A app.core.celery_app worker --loglevel=info
```

**前端**：
```bash
cd frontend
npm install
npm run dev
```

---

## 📝 使用流程

1. **注册/登录**
   - 访问 http://localhost:5173
   - 注册新账号（默认获得 10 积分）

2. **上传产品图片**
   - 拖拽或点击上传服装/鞋包图片
   - 支持 JPG/PNG，最大 10MB

3. **选择运镜模板**
   - 慢速推进
   - 360度旋转
   - 从下往上扫描
   - 动态变焦模糊
   - 多角度组合

4. **等待生成**
   - 实时查看4阶段进度
   - 预计 3-5 分钟

5. **下载视频**
   - 预览生成的视频
   - 下载或分享

---

## 🔧 高级配置

### 性能优化

1. **并发任务数**
```env
MAX_CONCURRENT_TASKS=5  # 根据服务器性能调整
```

2. **Celery Worker 数量**
```bash
celery -A app.core.celery_app worker --concurrency=4
```

3. **Redis 持久化**
```yaml
# docker-compose.yml
redis:
  command: redis-server --appendonly yes
```

### 存储配置

**S3**：
```env
STORAGE_PROVIDER=s3
AWS_REGION=us-east-1
S3_BUCKET_NAME=your-bucket
```

**阿里云 OSS**：
```env
STORAGE_PROVIDER=oss
OSS_ENDPOINT=oss-cn-hangzhou.aliyuncs.com
OSS_BUCKET_NAME=your-bucket
```

### AI 服务切换

系统会自动降级：
1. 优先使用 **Sora** 生成视频
2. 失败时降级到 **Veo 3.1**

配置优先级：
```python
# backend/app/services/ai/video_generation.py
prefer_sora=True  # 改为 False 使用 Veo
```

---

## 🐛 故障排查

### 常见问题

**1. 视频生成失败**
- 检查 AI API 密钥是否正确
- 查看 Celery worker 日志：`docker-compose logs celery_worker`
- 确认积分充足

**2. 上传图片失败**
- 检查文件格式（仅支持 JPG/PNG）
- 文件大小是否超过 10MB
- S3/OSS 配置是否正确

**3. 前端无法连接后端**
- 检查 CORS 配置
- 确认后端服务运行中：`curl http://localhost:8000/health`

**4. Celery 任务不执行**
- 检查 Redis 连接
- 查看 worker 日志
- 重启 Celery：`docker-compose restart celery_worker`

### 日志查看

```bash
# 所有服务
docker-compose logs -f

# 特定服务
docker-compose logs -f backend
docker-compose logs -f celery_worker

# Flower 监控
# 访问 http://localhost:5555
```

---

## 🌐 生产部署

### 使用生产配置

```bash
cd deploy
docker-compose -f docker-compose.prod.yml up -d
```

### Nginx + HTTPS

1. **获取 SSL 证书**（Let's Encrypt）
```bash
certbot certonly --standalone -d your-domain.com
```

2. **配置 Nginx**
```bash
# deploy/nginx.conf 已包含基础配置
# 添加 SSL 配置
```

3. **环境变量**
```env
ENVIRONMENT=production
FRONTEND_URL=https://your-domain.com
```

### 云平台部署

**AWS**：
- EC2：运行 Docker Compose
- ECS：容器服务
- S3：文件存储
- ElastiCache：Redis

**阿里云**：
- ECS：云服务器
- OSS：对象存储
- Redis：云数据库

---

## 📊 监控与维护

### Flower 任务监控

访问 http://localhost:5555 查看：
- 实时任务状态
- Worker 性能
- 任务队列长度
- 成功/失败率

### 数据库备份

```bash
# Supabase 自动备份
# 或手动导出
pg_dump -h your-db-host -U postgres your-db > backup.sql
```

### 清理临时文件

```bash
make clean

# 手动清理 Docker
docker system prune -a
```

---

## 🔐 安全建议

1. **更改默认密钥**
```env
JWT_SECRET_KEY=使用强随机字符串
```

2. **限制 CORS**
```python
# backend/app/core/config.py
CORS_ORIGINS = ["https://your-domain.com"]
```

3. **启用 HTTPS**
- 生产环境必须使用 HTTPS
- 配置 SSL 证书

4. **API 限流**
```python
# 建议添加 slowapi 或 fastapi-limiter
```

5. **环境变量保护**
- 不要提交 `.env` 到版本控制
- 使用密钥管理服务（AWS Secrets Manager / 阿里云KMS）

---

## 📞 支持

遇到问题？
1. 查看 README.md
2. 检查日志
3. 查阅 API 文档：http://localhost:8000/docs

---

**祝使用愉快！** 🎉

