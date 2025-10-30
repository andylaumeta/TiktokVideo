"""
上传相关的 Pydantic schemas
"""
from pydantic import BaseModel, Field
from typing import Optional


class UploadRequest(BaseModel):
    """上传请求模型"""
    template_id: str = Field(..., description="运镜模板ID")
    product_type: Optional[str] = Field("clothing", description="产品类型: clothing 或 shoes")
    metadata: Optional[dict] = Field(None, description="额外元数据")


class UploadResponse(BaseModel):
    """上传响应模型"""
    task_id: str
    video_id: str
    status: str
    message: str

