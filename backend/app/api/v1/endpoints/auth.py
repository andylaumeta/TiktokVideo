"""
用户认证接口
"""
from fastapi import APIRouter, HTTPException, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, EmailStr
from loguru import logger
from datetime import datetime, timedelta
import jwt
from passlib.context import CryptContext

from app.core.config import settings
from app.core.database import db

router = APIRouter()
security = HTTPBearer()

# 密码加密
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


class UserRegister(BaseModel):
    """用户注册模型"""
    email: EmailStr
    password: str
    full_name: str = None


class UserLogin(BaseModel):
    """用户登录模型"""
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    """Token响应模型"""
    access_token: str
    token_type: str
    user: dict


class UserResponse(BaseModel):
    """用户信息响应"""
    id: str
    email: str
    full_name: str | None
    credits: int
    created_at: datetime


def create_access_token(user_id: str) -> str:
    """创建访问令牌"""
    expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    
    to_encode = {
        "sub": user_id,
        "exp": expire
    }
    
    encoded_jwt = jwt.encode(
        to_encode,
        settings.JWT_SECRET_KEY,
        algorithm=settings.JWT_ALGORITHM
    )
    
    return encoded_jwt


def verify_token(token: str) -> dict:
    """验证令牌"""
    try:
        payload = jwt.decode(
            token,
            settings.JWT_SECRET_KEY,
            algorithms=[settings.JWT_ALGORITHM]
        )
        return payload
    except jwt.ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token has expired"
        )
    except jwt.JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token"
        )


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security)
) -> dict:
    """获取当前用户（依赖注入）"""
    token = credentials.credentials
    payload = verify_token(token)
    
    user_id = payload.get("sub")
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token payload"
        )
    
    user = await db.get_user_by_id(user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found"
        )
    
    return user


@router.post("/register", response_model=TokenResponse)
async def register(user_data: UserRegister):
    """
    用户注册
    
    - **email**: 用户邮箱
    - **password**: 密码
    - **full_name**: 全名（可选）
    """
    try:
        # 检查邮箱是否已存在
        existing_user = await db.get_user_by_email(user_data.email)
        if existing_user:
            raise HTTPException(
                status_code=400,
                detail="Email already registered"
            )
        
        # 加密密码
        password_hash = pwd_context.hash(user_data.password)
        
        # 创建用户
        user = await db.create_user(
            email=user_data.email,
            password_hash=password_hash,
            full_name=user_data.full_name
        )
        
        # 创建令牌
        access_token = create_access_token(user['id'])
        
        logger.info(f"New user registered: {user['email']}")
        
        return TokenResponse(
            access_token=access_token,
            token_type="bearer",
            user={
                "id": user['id'],
                "email": user['email'],
                "full_name": user['full_name'],
                "credits": user['credits']
            }
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Registration failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/login", response_model=TokenResponse)
async def login(credentials: UserLogin):
    """
    用户登录
    
    - **email**: 用户邮箱
    - **password**: 密码
    """
    try:
        # 查询用户
        user = await db.get_user_by_email(credentials.email)
        if not user:
            raise HTTPException(
                status_code=401,
                detail="Invalid email or password"
            )
        
        # 验证密码
        if not pwd_context.verify(credentials.password, user['password_hash']):
            raise HTTPException(
                status_code=401,
                detail="Invalid email or password"
            )
        
        # 创建令牌
        access_token = create_access_token(user['id'])
        
        logger.info(f"User logged in: {user['email']}")
        
        return TokenResponse(
            access_token=access_token,
            token_type="bearer",
            user={
                "id": user['id'],
                "email": user['email'],
                "full_name": user['full_name'],
                "credits": user['credits']
            }
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Login failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/me", response_model=UserResponse)
async def get_current_user_info(current_user: dict = Depends(get_current_user)):
    """
    获取当前用户信息
    """
    return UserResponse(**current_user)

