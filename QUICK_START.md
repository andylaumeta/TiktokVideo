# ⚡ 快速启动指南

## 🚨 重要提示

当前环境已部署，但**需要配置API密钥**才能正常使用AI功能。

### 当前状态

✅ **已完成**：
- Docker服务启动
- 前端界面可访问
- 后端API运行中

⚠️ **待配置**（使用AI功能必需）：
- Supabase数据库
- AI服务API密钥（Sora/Veo + Imagen）
- 云存储（S3/OSS）
- 背景移除服务

---

## 📋 必需配置步骤

### 1. Supabase 数据库配置 🔴 必需

**步骤**：

1. **注册Supabase**
   - 访问：https://supabase.com
   - 点击 "Start your project"
   - 创建新项目（选择离你最近的区域）

2. **获取连接信息**
   - 进入项目设置 → API
   - 复制：
     - `Project URL` → SUPABASE_URL
     - `anon public` → SUPABASE_KEY
     - `service_role` → SUPABASE_SERVICE_KEY

3. **初始化数据库**
   - 在Supabase控制台，进入 SQL Editor
   - 复制 `database/schema.sql` 的全部内容
   - 粘贴并执行

4. **更新 .env 文件**
   ```env
   SUPABASE_URL=https://xxxxx.supabase.co
   SUPABASE_KEY=eyJhbGciOi...
   SUPABASE_SERVICE_KEY=eyJhbGciOi...
   ```

### 2. AI服务配置 🔴 必需（至少一项）

#### 选项A：OpenAI Sora（推荐）

1. 访问：https://platform.openai.com
2. 创建API密钥
3. 更新配置：
   ```env
   OPENAI_API_KEY=sk-proj-...
   ```

#### 选项B：Google Imagen 3 + Veo 3.1

1. 访问：https://cloud.google.com
2. 启用Vertex AI API
3. 下载服务账号密钥JSON
4. 更新配置：
   ```env
   GOOGLE_CLOUD_PROJECT=your-project-id
   GOOGLE_APPLICATION_CREDENTIALS=/path/to/key.json
   ```

### 3. 云存储配置 🔴 必需

#### 选项A：AWS S3

1. 访问AWS控制台创建S3存储桶
2. 创建IAM用户获取访问密钥
3. 更新配置：
   ```env
   STORAGE_PROVIDER=s3
   AWS_ACCESS_KEY_ID=AKIA...
   AWS_SECRET_ACCESS_KEY=...
   S3_BUCKET_NAME=your-bucket-name
   ```

#### 选项B：阿里云OSS

1. 访问阿里云OSS控制台
2. 创建存储空间
3. 更新配置：
   ```env
   STORAGE_PROVIDER=oss
   OSS_ACCESS_KEY_ID=...
   OSS_ACCESS_KEY_SECRET=...
   OSS_BUCKET_NAME=...
   ```

### 4. 背景移除配置 🟡 可选

#### 选项A：本地rembg（免费，无需配置）
系统会自动使用本地处理，无需配置。

#### 选项B：Remove.bg API
1. 访问：https://www.remove.bg/api
2. 注册获取API密钥
3. 更新配置：
   ```env
   REMOVEBG_API_KEY=your-api-key
   ```

---

## 🔄 应用配置后的步骤

### 1. 重启服务
```bash
docker-compose restart
```

### 2. 验证配置
```bash
# 检查后端健康状态
curl http://localhost:8000/health

# 查看日志
docker-compose logs -f backend
```

### 3. 访问应用
- **前端**：http://localhost:5173
- **API文档**：http://localhost:8000/docs
- **任务监控**：http://localhost:5555

---

## 🧪 测试流程

配置完成后：

1. **注册账号**
   - 访问 http://localhost:5173
   - 填写邮箱和密码注册

2. **上传图片**
   - 准备一张服装或鞋子的产品图
   - 拖拽上传

3. **选择模板**
   - 选择喜欢的运镜风格

4. **等待生成**
   - 观察4阶段进度
   - 预计3-5分钟

5. **下载视频**
   - 生成完成后预览
   - 点击下载

---

## 💰 成本估算

使用AI服务会产生费用：

| 服务 | 成本/视频 | 备注 |
|------|----------|------|
| Remove.bg | $0.02-0.05 | 或使用免费rembg |
| Imagen 3 | $0.50-1.00 | 虚拟试穿 |
| Sora | $0.50-2.00 | 视频生成 |
| **总计** | **$1-3** | 单个视频 |

**建议**：
- 开发测试阶段使用免费的rembg
- 限制并发任务数
- 监控API使用量

---

## 🐛 常见问题

### 无法连接数据库
- 确认Supabase配置正确
- 检查网络连接
- 查看后端日志

### AI服务调用失败
- 验证API密钥有效性
- 检查账户额度
- 查看Celery worker日志

### 视频生成卡住
- 检查Celery worker状态
- 查看Flower监控面板
- 重启worker：`docker-compose restart celery_worker`

---

## 📞 获取帮助

- **API文档**：http://localhost:8000/docs
- **查看日志**：`docker-compose logs -f`
- **重启服务**：`docker-compose restart`
- **完全重置**：`docker-compose down -v && docker-compose up -d`

---

## ⚡ 快速命令

```bash
# 启动服务
docker-compose up -d

# 停止服务
docker-compose down

# 重启服务
docker-compose restart

# 查看日志
docker-compose logs -f

# 查看特定服务日志
docker-compose logs -f backend
docker-compose logs -f celery_worker

# 进入后端容器
docker-compose exec backend bash

# 清理并重建
docker-compose down -v
docker-compose build --no-cache
docker-compose up -d
```

---

**配置完成后，您的TikTok视频生成器就可以使用了！** 🎉

