"""
文件上传接口
"""
from fastapi import APIRouter, UploadFile, File, Form, HTTPException, Depends
from loguru import logger

from app.core.storage import storage
from app.core.database import db
from app.schemas.upload import UploadResponse
from app.tasks.pipeline import create_video_pipeline
from app.api.v1.endpoints.auth import get_current_user

router = APIRouter()


@router.post("/", response_model=UploadResponse)
async def upload_image(
    file: UploadFile = File(..., description="产品图片（JPG/PNG）"),
    template_id: str = Form(..., description="运镜模板ID"),
    product_type: str = Form("clothing", description="产品类型"),
    current_user: dict = Depends(get_current_user)
):
    """
    上传产品图片并创建视频生成任务
    
    - **file**: 图片文件（JPG/PNG，最大10MB）
    - **template_id**: 选择的运镜模板ID
    - **product_type**: 产品类型（clothing 或 shoes）
    """
    try:
        user_id = current_user['id']
        logger.info(f"Upload request from user {user_id}")
        
        # 1. 验证文件类型
        if file.content_type not in ['image/jpeg', 'image/png']:
            raise HTTPException(
                status_code=400,
                detail="Invalid file type. Only JPG and PNG are supported."
            )
        
        # 2. 验证文件大小（10MB）
        file_content = await file.read()
        file_size = len(file_content)
        
        if file_size > 10 * 1024 * 1024:  # 10MB
            raise HTTPException(
                status_code=400,
                detail="File size exceeds 10MB limit"
            )
        
        logger.debug(f"File validated: {file.filename}, size: {file_size} bytes")
        
        # 3. 验证模板是否存在
        template = await db.get_template_by_id(template_id)
        if not template:
            raise HTTPException(status_code=404, detail="Template not found")
        
        # 4. 上传原始图片到存储
        logger.debug("Uploading image to storage...")
        image_url = await storage.upload_file(
            file_data=file_content,
            folder='uploads',
            filename=file.filename,
            content_type=file.content_type
        )
        
        logger.info(f"Image uploaded: {image_url}")
        
        # 5. 准备元数据
        metadata = {
            'product_type': product_type,
            'original_filename': file.filename,
            'file_size': file_size,
            'content_type': file.content_type
        }
        
        # 6. 创建视频生成流水线
        task_id = create_video_pipeline(
            user_id=user_id,
            image_url=image_url,
            template_id=template_id,
            metadata=metadata
        )
        
        # 7. 获取视频ID
        video = await db.get_video_by_task_id(task_id)
        
        return UploadResponse(
            task_id=task_id,
            video_id=video['id'],
            status="pending",
            message="Video generation started successfully"
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Upload failed: {e}")
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")

