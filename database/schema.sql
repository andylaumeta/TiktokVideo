-- ================================
-- TikTok 视频生成工具 - 数据库Schema
-- ================================
-- 数据库: PostgreSQL (Supabase)
-- 版本: 1.0

-- 启用 UUID 扩展
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- ================================
-- 表1: 用户表
-- ================================
CREATE TABLE IF NOT EXISTS users (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255),
    full_name VARCHAR(100),
    avatar_url TEXT,
    credits INT DEFAULT 10,  -- 用户剩余生成次数
    is_active BOOLEAN DEFAULT TRUE,
    is_superuser BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    last_login_at TIMESTAMP WITH TIME ZONE
);

-- 用户表索引
CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_created_at ON users(created_at DESC);

-- ================================
-- 表2: 任务表
-- ================================
CREATE TABLE IF NOT EXISTS tasks (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    celery_task_id VARCHAR(255) UNIQUE,
    status VARCHAR(50) NOT NULL DEFAULT 'pending',
    -- 状态: pending, processing, completed, failed, cancelled
    current_stage INT DEFAULT 0,
    -- 阶段: 0=初始化, 1=抠图, 2=虚拟试穿, 3=视频生成, 4=后处理
    total_stages INT DEFAULT 4,
    progress_percentage INT DEFAULT 0,
    error_message TEXT,
    error_code VARCHAR(50),
    retry_count INT DEFAULT 0,
    started_at TIMESTAMP WITH TIME ZONE,
    completed_at TIMESTAMP WITH TIME ZONE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- 任务表索引
CREATE INDEX idx_tasks_user_id ON tasks(user_id);
CREATE INDEX idx_tasks_status ON tasks(status);
CREATE INDEX idx_tasks_celery_task_id ON tasks(celery_task_id);
CREATE INDEX idx_tasks_created_at ON tasks(created_at DESC);

-- ================================
-- 表3: 视频表
-- ================================
CREATE TABLE IF NOT EXISTS videos (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    task_id UUID REFERENCES tasks(id) ON DELETE CASCADE,
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    template_id UUID REFERENCES templates(id),
    
    -- 文件 URLs
    original_image_url TEXT NOT NULL,
    extracted_image_url TEXT,  -- 抠图后的产品图
    tryon_images_urls JSONB,   -- 虚拟试穿生成的多角度图片 [url1, url2, ...]
    generated_video_url TEXT,  -- AI生成的原始视频
    final_video_url TEXT,      -- 后处理后的最终视频
    thumbnail_url TEXT,        -- 视频缩略图
    
    -- 元数据
    metadata JSONB,
    -- {
    --   "product_type": "clothing/shoes",
    --   "detected_colors": ["red", "blue"],
    --   "video_duration": 15,
    --   "file_size": 12345678,
    --   "resolution": "1080x1920"
    -- }
    
    -- 统计数据
    view_count INT DEFAULT 0,
    download_count INT DEFAULT 0,
    
    -- 标记
    is_public BOOLEAN DEFAULT FALSE,
    is_deleted BOOLEAN DEFAULT FALSE,
    
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- 视频表索引
CREATE INDEX idx_videos_user_id ON videos(user_id);
CREATE INDEX idx_videos_task_id ON videos(task_id);
CREATE INDEX idx_videos_template_id ON videos(template_id);
CREATE INDEX idx_videos_created_at ON videos(created_at DESC);
CREATE INDEX idx_videos_is_deleted ON videos(is_deleted);

-- ================================
-- 表4: 模板表
-- ================================
CREATE TABLE IF NOT EXISTS templates (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name VARCHAR(100) NOT NULL,
    display_name VARCHAR(100) NOT NULL,
    description TEXT,
    category VARCHAR(50),  -- push_in, rotation, pan, multi_angle
    
    -- 运镜配置
    camera_movements JSONB NOT NULL,
    -- {
    --   "type": "push_in",
    --   "duration": 15,
    --   "speed": "slow",
    --   "effects": ["blur", "fade"]
    -- }
    
    -- Prompt 模板
    prompt_template TEXT NOT NULL,
    -- "Slow smooth camera push-in movement, cinematic lighting, TikTok style, {duration}s"
    
    -- 预览
    thumbnail_url TEXT,
    preview_video_url TEXT,  -- 示例视频
    
    -- 适用范围
    applicable_categories JSONB,  -- ["clothing", "shoes"]
    
    -- 状态
    is_active BOOLEAN DEFAULT TRUE,
    is_premium BOOLEAN DEFAULT FALSE,  -- 是否为付费模板
    
    -- 统计
    usage_count INT DEFAULT 0,
    average_rating DECIMAL(3,2) DEFAULT 0.00,
    
    -- 排序
    sort_order INT DEFAULT 0,
    
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- 模板表索引
CREATE INDEX idx_templates_is_active ON templates(is_active);
CREATE INDEX idx_templates_category ON templates(category);
CREATE INDEX idx_templates_sort_order ON templates(sort_order);

-- ================================
-- 表5: 用户操作日志表
-- ================================
CREATE TABLE IF NOT EXISTS activity_logs (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    action VARCHAR(50) NOT NULL,
    -- upload, generate, download, delete, view
    resource_type VARCHAR(50),  -- video, template
    resource_id UUID,
    ip_address INET,
    user_agent TEXT,
    metadata JSONB,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- 日志表索引
CREATE INDEX idx_activity_logs_user_id ON activity_logs(user_id);
CREATE INDEX idx_activity_logs_action ON activity_logs(action);
CREATE INDEX idx_activity_logs_created_at ON activity_logs(created_at DESC);

-- ================================
-- 触发器：自动更新 updated_at
-- ================================
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ language 'plpgsql';

CREATE TRIGGER update_users_updated_at BEFORE UPDATE ON users
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_tasks_updated_at BEFORE UPDATE ON tasks
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_videos_updated_at BEFORE UPDATE ON videos
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_templates_updated_at BEFORE UPDATE ON templates
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- ================================
-- 初始数据：默认运镜模板
-- ================================
INSERT INTO templates (name, display_name, description, category, camera_movements, prompt_template, applicable_categories, is_active, sort_order)
VALUES
    (
        'zoom_in_smooth',
        '慢速推进',
        '镜头从全身慢慢推进到半身特写，适合展示整体搭配',
        'push_in',
        '{"type": "push_in", "duration": 15, "speed": "slow", "start_distance": "wide", "end_distance": "medium"}',
        'Slow smooth camera push-in movement from full body to medium shot, professional fashion photography, cinematic lighting, TikTok trending style, {duration} seconds',
        '["clothing", "shoes"]',
        TRUE,
        1
    ),
    (
        'rotate_360',
        '360度旋转',
        '镜头围绕模特360度旋转，全方位展示产品细节',
        'rotation',
        '{"type": "rotation", "duration": 15, "speed": "medium", "degrees": 360, "axis": "vertical"}',
        'Smooth 360-degree camera rotation around fashion model, dynamic movement, professional studio lighting, TikTok viral style, {duration} seconds',
        '["clothing", "shoes"]',
        TRUE,
        2
    ),
    (
        'pan_up_vertical',
        '从下往上扫描',
        '镜头从脚部向上扫描到面部，适合展示全身穿搭',
        'pan',
        '{"type": "pan_vertical", "duration": 15, "speed": "medium", "direction": "bottom_to_top"}',
        'Vertical camera pan from shoes to face, smooth upward movement, trendy TikTok fashion style, dynamic lighting, {duration} seconds',
        '["clothing", "shoes"]',
        TRUE,
        3
    ),
    (
        'dynamic_blur',
        '动态变焦模糊',
        '变焦配合景深变化，营造时尚大片感',
        'push_in',
        '{"type": "zoom_blur", "duration": 15, "speed": "fast", "blur_intensity": "medium"}',
        'Dynamic zoom with depth of field blur effect, fashionable and modern, TikTok aesthetic, cinematic quality, {duration} seconds',
        '["clothing", "shoes"]',
        TRUE,
        4
    ),
    (
        'multi_angle_combo',
        '多角度组合',
        '快速切换多个角度，展示产品不同侧面',
        'multi_angle',
        '{"type": "multi_angle", "duration": 15, "angles": ["front", "side", "back", "detail"], "cuts": 4}',
        'Multiple camera angles showcase, quick cuts between front, side, back and detail shots, energetic TikTok editing style, {duration} seconds',
        '["clothing", "shoes"]',
        TRUE,
        5
    );

-- ================================
-- 视图：用户统计
-- ================================
CREATE OR REPLACE VIEW user_stats AS
SELECT 
    u.id,
    u.email,
    u.full_name,
    u.credits,
    COUNT(DISTINCT t.id) as total_tasks,
    COUNT(DISTINCT CASE WHEN t.status = 'completed' THEN t.id END) as completed_tasks,
    COUNT(DISTINCT v.id) as total_videos,
    SUM(v.view_count) as total_views,
    SUM(v.download_count) as total_downloads,
    u.created_at,
    u.last_login_at
FROM users u
LEFT JOIN tasks t ON u.id = t.user_id
LEFT JOIN videos v ON u.id = v.user_id AND v.is_deleted = FALSE
GROUP BY u.id, u.email, u.full_name, u.credits, u.created_at, u.last_login_at;

-- ================================
-- 函数：扣除用户积分
-- ================================
CREATE OR REPLACE FUNCTION deduct_user_credits(user_uuid UUID, amount INT)
RETURNS BOOLEAN AS $$
DECLARE
    current_credits INT;
BEGIN
    SELECT credits INTO current_credits FROM users WHERE id = user_uuid FOR UPDATE;
    
    IF current_credits >= amount THEN
        UPDATE users SET credits = credits - amount WHERE id = user_uuid;
        RETURN TRUE;
    ELSE
        RETURN FALSE;
    END IF;
END;
$$ LANGUAGE plpgsql;

-- ================================
-- 注释
-- ================================
COMMENT ON TABLE users IS '用户表：存储用户账号信息';
COMMENT ON TABLE tasks IS '任务表：跟踪视频生成任务状态';
COMMENT ON TABLE videos IS '视频表：存储生成的视频及相关资源';
COMMENT ON TABLE templates IS '模板表：运镜模板配置';
COMMENT ON TABLE activity_logs IS '操作日志表：记录用户行为';

COMMENT ON COLUMN tasks.current_stage IS '当前阶段: 0=初始化, 1=抠图, 2=虚拟试穿, 3=视频生成, 4=后处理';
COMMENT ON COLUMN videos.metadata IS 'JSON格式存储产品类型、颜色、分辨率等信息';
COMMENT ON COLUMN templates.camera_movements IS 'JSON格式存储运镜参数配置';

