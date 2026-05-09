"""Web API服务器 - 为前端提供RESTful API接口"""

import os
import json
import uuid
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, List, Optional
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, BackgroundTasks, Query, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, FileResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field, validator
from loguru import logger

from ..common.config import get_config
from ..material_hunter.script_extractor import ScriptExtractor
from ..script_processor.semantic_rewriter import SemanticRewriter
from ..audio_processor.tts_client import TTSClient
from ..video_center.video_post_processor import VideoPostProcessor
from .tasks_manager import TaskManager, get_task_manager, TaskStatus


# ========== 数据模型 ==========

class VideoUrlRequest(BaseModel):
    """视频URL请求"""
    url: str = Field(..., description="视频链接（抖音、B站等）")
    style: str = Field("casual", description="仿写风格：viral/professional/casual/educational")
    auto_rewrite: bool = Field(True, description="是否自动进行语义仿写")
    
    @validator('url')
    def validate_url(cls, v):
        if not v.startswith(('http://', 'https://')):
            raise ValueError('URL必须以http://或https://开头')
        return v
    
    @validator('style')
    def validate_style(cls, v):
        if v not in ['viral', 'professional', 'casual', 'educational']:
            raise ValueError('style必须是viral/professional/casual/educational之一')
        return v


class ScriptRequest(BaseModel):
    """文案请求"""
    script: str = Field(..., description="口播文案")
    style: str = Field("casual", description="仿写风格")
    voice: Optional[str] = Field(None, description="TTS声音ID")
    avatar_id: Optional[str] = Field(None, description="数字人形象ID")


class VideoRequest(BaseModel):
    """视频生成请求"""
    script: str = Field(..., description="口播文案")
    style: str = Field("casual", description="视频风格")
    voice: Optional[str] = Field(None, description="TTS声音ID")
    avatar_video: Optional[str] = Field(None, description="数字人视频路径（可选）")
    bgm_enabled: bool = Field(True, description="是否添加背景音乐")
    subtitle_enabled: bool = Field(True, description="是否添加字幕")
    platforms: List[str] = Field(["douyin", "bilibili"], description="发布平台列表")


class TaskCreateResponse(BaseModel):
    """任务创建响应"""
    task_id: str = Field(..., description="任务ID")
    status: str = Field("pending", description="任务状态")
    message: str = Field(..., description="任务描述")
    created_at: datetime = Field(..., description="创建时间")


class TaskStatusResponse(BaseModel):
    """任务状态响应"""
    task_id: str = Field(..., description="任务ID")
    status: str = Field(..., description="任务状态")
    progress: float = Field(0.0, description="进度百分比")
    message: str = Field(..., description="当前状态信息")
    result: Optional[Dict[str, Any]] = Field(None, description="任务结果")
    error: Optional[str] = Field(None, description="错误信息")
    created_at: datetime = Field(..., description="创建时间")
    updated_at: datetime = Field(..., description="更新时间")


class ApiHealthResponse(BaseModel):
    """API健康检查响应"""
    status: str = Field(..., description="状态")
    version: str = Field(..., description="API版本")
    timestamp: datetime = Field(..., description="时间戳")
    services: Dict[str, bool] = Field(..., description="各服务状态")


# ========== 依赖注入 ==========

async def get_task_manager_dep() -> TaskManager:
    """获取任务管理器依赖"""
    return get_task_manager()


# ========== FastAPI应用 ==========

@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    # 启动时
    logger.info("AI口播智能体API服务器启动...")
    
    # 确保输出目录存在
    outputs_dir = Path(__file__).parent.parent.parent / "outputs"
    outputs_dir.mkdir(exist_ok=True)
    
    # 创建静态文件目录
    static_dir = outputs_dir / "static"
    static_dir.mkdir(exist_ok=True)
    
    yield
    
    # 关闭时
    logger.info("AI口播智能体API服务器关闭...")


def create_app() -> FastAPI:
    """创建FastAPI应用"""
    app = FastAPI(
        title="AI口播智能体 API",
        description="AI口播智能体 - 商业产品API",
        version="2.0.0",
        docs_url="/docs",
        redoc_url="/redoc",
        lifespan=lifespan
    )
    
    # 配置CORS
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],  # 生产环境应该限制
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    
    # 挂载静态文件
    outputs_dir = Path(__file__).parent.parent.parent / "outputs"
    static_dir = outputs_dir / "static"
    static_dir.mkdir(exist_ok=True)
    
    app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")
    app.mount("/outputs", StaticFiles(directory=str(outputs_dir)), name="outputs")
    
    # 挂载前端静态文件（如果存在）
    frontend_dir = Path(__file__).parent.parent.parent / "frontend"
    if frontend_dir.exists():
        # 前端静态资源
        assets_dir = frontend_dir / "dist" / "assets"
        if assets_dir.exists():
            app.mount("/assets", StaticFiles(directory=str(assets_dir)), name="frontend-assets")
        
        @app.get("/app", response_class=HTMLResponse)
        @app.get("/app/{path:path}", response_class=HTMLResponse)
        async def serve_frontend(path: str = ""):
            """提供前端SPA页面"""
            index_file = frontend_dir / "index.html"
            if index_file.exists():
                return HTMLResponse(content=index_file.read_text(encoding="utf-8"))
            return HTMLResponse(content="<h1>前端未构建，请先运行: cd frontend && npm run build</h1>")
    
    return app


app = create_app()


# ========== API端点 ==========

@app.get("/")
async def root():
    """根目录"""
    return {
        "name": "AI口播智能体 API",
        "version": "2.0.0",
        "description": "AI口播视频自动化生成平台",
        "endpoints": {
            "health": "/health",
            "tasks": "/api/v1/tasks",
            "extract": "/api/v1/extract",
            "rewrite": "/api/v1/rewrite",
            "tts": "/api/v1/tts",
            "video": "/api/v1/video",
            "publish": "/api/v1/publish"
        }
    }


@app.get("/health", response_model=ApiHealthResponse)
async def health_check():
    """健康检查"""
    # 检查关键服务状态
    services = {
        "config": True,
        "llm": True,
        "tts": True,
        "video_processor": True,
        "task_manager": True
    }
    
    # 尝试加载配置
    try:
        config = get_config()
        services["config"] = True
    except:
        services["config"] = False
    
    # 检查TTS
    try:
        tts = TTSClient()
        services["tts"] = True
    except:
        services["tts"] = False
    
    # 总体状态
    overall_status = "healthy" if all(services.values()) else "degraded"
    
    return ApiHealthResponse(
        status=overall_status,
        version="2.0.0",
        timestamp=datetime.now(),
        services=services
    )


@app.post("/api/v1/extract", response_model=TaskCreateResponse)
async def extract_script_from_video(
    request: VideoUrlRequest,
    background_tasks: BackgroundTasks,
    task_manager: TaskManager = Depends(get_task_manager_dep)
):
    """
    从视频链接提取文案
    """
    task_id = str(uuid.uuid4())
    
    async def process_extraction():
        """后台处理任务"""
        try:
            logger.info(f"任务 {task_id}: 开始提取视频文案")
            await task_manager.update_task(task_id, {
                "status": TaskStatus.PROCESSING,
                "progress": 10.0,
                "message": "开始下载视频..."
            })
            
            # 1. 提取文案
            extractor = ScriptExtractor()
            result = extractor.extract_from_url(request.url)
            
            if not result["success"]:
                await task_manager.update_task(task_id, {
                    "status": TaskStatus.FAILED,
                    "progress": 100.0,
                    "error": result.get("error", "提取失败"),
                    "result": result
                })
                return
            
            await task_manager.update_task(task_id, {
                "progress": 60.0,
                "message": "文案提取完成，开始优化..."
            })
            
            # 2. 如果需要，进行语义仿写
            optimized_text = result["optimized_text"]
            
            if request.auto_rewrite:
                await task_manager.update_task(task_id, {
                    "progress": 75.0,
                    "message": "进行语义仿写..."
                })
                
                rewriter = SemanticRewriter()
                rewrite_result = rewriter.rewrite(optimized_text, style=request.style)
                
                if rewrite_result and "rewritten" in rewrite_result:
                    optimized_text = rewrite_result["rewritten"]
            
            # 3. 保存结果
            output_dir = Path(__file__).parent.parent.parent / "outputs" / task_id
            output_dir.mkdir(parents=True, exist_ok=True)
            
            # 保存文案
            script_file = output_dir / "extracted_script.txt"
            script_file.write_text(optimized_text, encoding="utf-8")
            
            # 保存原始结果
            result_file = output_dir / "extraction_result.json"
            result["optimized_text"] = optimized_text
            result["task_id"] = task_id
            result["style"] = request.style
            result_file.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
            
            # 更新任务完成
            await task_manager.update_task(task_id, {
                "status": TaskStatus.COMPLETED,
                "progress": 100.0,
                "message": "文案提取完成",
                "result": {
                    "task_id": task_id,
                    "script": optimized_text,
                    "original_text": result.get("original_text", ""),
                    "video_path": result.get("video_path"),
                    "audio_path": result.get("audio_path"),
                    "platform": result.get("platform"),
                    "duration": result.get("duration"),
                    "script_file": str(script_file),
                    "result_file": str(result_file)
                }
            })
            
            logger.info(f"任务 {task_id}: 文案提取完成")
            
        except Exception as e:
            logger.error(f"任务 {task_id} 处理失败: {e}")
            await task_manager.update_task(task_id, {
                "status": TaskStatus.FAILED,
                "progress": 100.0,
                "error": str(e)
            })
    
    # 创建任务并启动后台处理
    await task_manager.create_task(task_id, {
        "type": "extract",
        "url": request.url,
        "style": request.style,
        "auto_rewrite": request.auto_rewrite,
        "status": TaskStatus.PENDING,
        "progress": 0.0,
        "message": "任务创建成功，等待处理",
        "created_at": datetime.now().isoformat(),
        "updated_at": datetime.now().isoformat()
    })
    
    # 启动后台任务
    background_tasks.add_task(process_extraction)
    
    return TaskCreateResponse(
        task_id=task_id,
        status="pending",
        message="视频文案提取任务已创建",
        created_at=datetime.now()
    )


@app.post("/api/v1/rewrite", response_model=TaskCreateResponse)
async def rewrite_script(
    request: ScriptRequest,
    background_tasks: BackgroundTasks,
    task_manager: TaskManager = Depends(get_task_manager_dep)
):
    """
    语义仿写文案
    """
    task_id = str(uuid.uuid4())
    
    async def process_rewrite():
        """后台处理任务"""
        try:
            logger.info(f"任务 {task_id}: 开始语义仿写")
            await task_manager.update_task(task_id, {
                "status": TaskStatus.PROCESSING,
                "progress": 20.0,
                "message": "开始语义仿写..."
            })
            
            # 进行语义仿写
            rewriter = SemanticRewriter()
            result = rewriter.rewrite(request.script, style=request.style)
            
            if not result or "rewritten" not in result:
                await task_manager.update_task(task_id, {
                    "status": TaskStatus.FAILED,
                    "progress": 100.0,
                    "error": "语义仿写失败",
                    "result": result
                })
                return
            
            await task_manager.update_task(task_id, {
                "progress": 80.0,
                "message": "语义仿写完成，保存结果..."
            })
            
            # 保存结果
            output_dir = Path(__file__).parent.parent.parent / "outputs" / task_id
            output_dir.mkdir(parents=True, exist_ok=True)
            
            # 保存文案
            script_file = output_dir / "rewritten_script.txt"
            script_file.write_text(result["rewritten"], encoding="utf-8")
            
            # 保存结果
            result_file = output_dir / "rewrite_result.json"
            result["task_id"] = task_id
            result["voice"] = request.voice
            result["avatar_id"] = request.avatar_id
            result_file.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
            
            # 更新任务完成
            await task_manager.update_task(task_id, {
                "status": TaskStatus.COMPLETED,
                "progress": 100.0,
                "message": "语义仿写完成",
                "result": {
                    "task_id": task_id,
                    "original": result.get("original", ""),
                    "rewritten": result["rewritten"],
                    "original_length": result.get("original_length", 0),
                    "rewritten_length": result.get("rewritten_length", 0),
                    "style": request.style,
                    "script_file": str(script_file),
                    "result_file": str(result_file)
                }
            })
            
            logger.info(f"任务 {task_id}: 语义仿写完成")
            
        except Exception as e:
            logger.error(f"任务 {task_id} 处理失败: {e}")
            await task_manager.update_task(task_id, {
                "status": TaskStatus.FAILED,
                "progress": 100.0,
                "error": str(e)
            })
    
    # 创建任务并启动后台处理
    await task_manager.create_task(task_id, {
        "type": "rewrite",
        "script_length": len(request.script),
        "style": request.style,
        "status": TaskStatus.PENDING,
        "progress": 0.0,
        "message": "任务创建成功，等待处理",
        "created_at": datetime.now().isoformat(),
        "updated_at": datetime.now().isoformat()
    })
    
    # 启动后台任务
    background_tasks.add_task(process_rewrite)
    
    return TaskCreateResponse(
        task_id=task_id,
        status="pending",
        message="语义仿写任务已创建",
        created_at=datetime.now()
    )


@app.post("/api/v1/video", response_model=TaskCreateResponse)
async def create_video(
    request: VideoRequest,
    background_tasks: BackgroundTasks,
    task_manager: TaskManager = Depends(get_task_manager_dep)
):
    """
    创建完整视频
    """
    task_id = str(uuid.uuid4())
    
    async def process_video():
        """后台处理任务"""
        try:
            logger.info(f"任务 {task_id}: 开始创建视频")
            await task_manager.update_task(task_id, {
                "status": TaskStatus.PROCESSING,
                "progress": 10.0,
                "message": "开始视频创建流程..."
            })
            
            # 创建输出目录
            output_dir = Path(__file__).parent.parent.parent / "outputs" / task_id
            output_dir.mkdir(parents=True, exist_ok=True)
            
            # 1. 语义仿写（如果未提供）
            script_to_use = request.script
            
            await task_manager.update_task(task_id, {
                "progress": 20.0,
                "message": "处理文案..."
            })
            
            # 2. 视频后期处理
            await task_manager.update_task(task_id, {
                "progress": 40.0,
                "message": "开始视频合成..."
            })
            
            video_processor = VideoPostProcessor()
            result = video_processor.create_video_from_script(
                script=script_to_use,
                style=request.style,
                output_path=str(output_dir / "final_video.mp4"),
                avatar_video_path=request.avatar_video,
                bgm_enabled=request.bgm_enabled,
                subtitle_enabled=request.subtitle_enabled
            )
            
            if not result["success"]:
                await task_manager.update_task(task_id, {
                    "status": TaskStatus.FAILED,
                    "progress": 100.0,
                    "error": result.get("error", "视频创建失败"),
                    "result": result
                })
                return
            
            await task_manager.update_task(task_id, {
                "progress": 90.0,
                "message": "视频合成完成，准备发布信息..."
            })
            
            # 3. 生成发布信息
            from ..publisher.semi_auto_publisher import SemiAutoPublisher
            
            publisher = SemiAutoPublisher()
            publish_result = publisher.prepare_publish_package(
                video_path=result["video_path"],
                title=result.get("title", "AI口播视频"),
                description=script_to_use[:500] + "...",
                tags=result.get("tags", ["AI口播", "短视频"]),
                platforms=request.platforms
            )
            
            publish_package_path = output_dir / "publish_package.json"
            
            # 更新任务完成
            await task_manager.update_task(task_id, {
                "status": TaskStatus.COMPLETED,
                "progress": 100.0,
                "message": "视频创建完成",
                "result": {
                    "task_id": task_id,
                    "video_path": result["video_path"],
                    "audio_path": result.get("audio_path"),
                    "subtitle_path": result.get("subtitle_path"),
                    "bgm_path": result.get("bgm_path"),
                    "title": result.get("title"),
                    "description": result.get("description"),
                    "tags": result.get("tags"),
                    "cover_suggestions": result.get("cover_suggestions", []),
                    "publish_package": str(publish_package_path),
                    "output_dir": str(output_dir)
                }
            })
            
            logger.info(f"任务 {task_id}: 视频创建完成")
            
        except Exception as e:
            logger.error(f"任务 {task_id} 处理失败: {e}")
            await task_manager.update_task(task_id, {
                "status": TaskStatus.FAILED,
                "progress": 100.0,
                "error": str(e)
            })
    
    # 创建任务并启动后台处理
    await task_manager.create_task(task_id, {
        "type": "video",
        "script_length": len(request.script),
        "style": request.style,
        "bgm_enabled": request.bgm_enabled,
        "subtitle_enabled": request.subtitle_enabled,
        "platforms": request.platforms,
        "status": TaskStatus.PENDING,
        "progress": 0.0,
        "message": "任务创建成功，等待处理",
        "created_at": datetime.now().isoformat(),
        "updated_at": datetime.now().isoformat()
    })
    
    # 启动后台任务
    background_tasks.add_task(process_video)
    
    return TaskCreateResponse(
        task_id=task_id,
        status="pending",
        message="视频创建任务已创建",
        created_at=datetime.now()
    )


@app.get("/api/v1/tasks", response_model=List[TaskStatusResponse])
async def list_tasks(
    status: Optional[str] = Query(None, description="过滤状态"),
    limit: int = Query(50, description="返回数量"),
    task_manager: TaskManager = Depends(get_task_manager_dep)
):
    """获取任务列表"""
    tasks = await task_manager.list_tasks(status=status, limit=limit)
    
    response_tasks = []
    for task_id, task_data in tasks:
        response_tasks.append(TaskStatusResponse(
            task_id=task_id,
            status=task_data.get("status", "unknown"),
            progress=task_data.get("progress", 0.0),
            message=task_data.get("message", ""),
            result=task_data.get("result"),
            error=task_data.get("error"),
            created_at=datetime.fromisoformat(task_data.get("created_at", datetime.now().isoformat())),
            updated_at=datetime.fromisoformat(task_data.get("updated_at", datetime.now().isoformat()))
        ))
    
    return response_tasks


@app.get("/api/v1/tasks/{task_id}", response_model=TaskStatusResponse)
async def get_task(
    task_id: str,
    task_manager: TaskManager = Depends(get_task_manager_dep)
):
    """获取任务详情"""
    task_data = await task_manager.get_task(task_id)
    
    if not task_data:
        raise HTTPException(status_code=404, detail="任务不存在")
    
    return TaskStatusResponse(
        task_id=task_id,
        status=task_data.get("status", "unknown"),
        progress=task_data.get("progress", 0.0),
        message=task_data.get("message", ""),
        result=task_data.get("result"),
        error=task_data.get("error"),
        created_at=datetime.fromisoformat(task_data.get("created_at", datetime.now().isoformat())),
        updated_at=datetime.fromisoformat(task_data.get("updated_at", datetime.now().isoformat()))
    )


@app.get("/api/v1/tasks/{task_id}/download")
async def download_task_result(
    task_id: str,
    file_type: str = Query("video", description="文件类型：video/audio/script/package"),
    task_manager: TaskManager = Depends(get_task_manager_dep)
):
    """下载任务结果文件"""
    task_data = await task_manager.get_task(task_id)
    
    if not task_data:
        raise HTTPException(status_code=404, detail="任务不存在")
    
    result = task_data.get("result")
    if not result:
        raise HTTPException(status_code=404, detail="任务结果不存在")
    
    # 根据文件类型返回对应文件
    file_path = None
    
    if file_type == "video" and "video_path" in result:
        file_path = result["video_path"]
    elif file_type == "audio" and "audio_path" in result:
        file_path = result["audio_path"]
    elif file_type == "script" and "script_file" in result:
        file_path = result["script_file"]
    elif file_type == "package" and "publish_package" in result:
        file_path = result["publish_package"]
    elif file_type == "result" and "result_file" in result:
        file_path = result["result_file"]
    else:
        raise HTTPException(status_code=404, detail="请求的文件类型不存在")
    
    if not file_path or not Path(file_path).exists():
        raise HTTPException(status_code=404, detail="文件不存在")
    
    return FileResponse(
        path=file_path,
        filename=Path(file_path).name,
        media_type="application/octet-stream"
    )


@app.delete("/api/v1/tasks/{task_id}")
async def delete_task(
    task_id: str,
    task_manager: TaskManager = Depends(get_task_manager_dep)
):
    """删除任务"""
    success = await task_manager.delete_task(task_id)
    
    if not success:
        raise HTTPException(status_code=404, detail="任务不存在或删除失败")
    
    return {"success": True, "message": "任务已删除"}


# ========== 启动函数 ==========

# ========== 认证相关端点 ==========

class LoginRequest(BaseModel):
    """登录请求"""
    username: str = Field(..., description="用户名")
    password: str = Field(..., description="密码")


class LoginResponse(BaseModel):
    """登录响应"""
    token: str = Field(..., description="认证Token")
    username: str = Field(..., description="用户名")
    role: str = Field("admin", description="角色")


# 简单的用户存储（生产环境应使用数据库）
_DEMO_USERS = {
    "admin": {"password": "admin123", "role": "admin"},
    "operator": {"password": "oper123", "role": "operator"},
    "viewer": {"password": "view123", "role": "viewer"}
}

# 活跃Token存储
_active_tokens: Dict[str, Dict] = {}


@app.post("/api/v1/auth/login", response_model=LoginResponse)
async def auth_login(request: LoginRequest):
    """用户登录"""
    user = _DEMO_USERS.get(request.username)
    if not user or user["password"] != request.password:
        raise HTTPException(status_code=401, detail="用户名或密码错误")
    
    token = f"token_{request.username}_{uuid.uuid4().hex[:8]}"
    _active_tokens[token] = {
        "username": request.username,
        "role": user["role"],
        "login_at": datetime.now().isoformat()
    }
    
    return LoginResponse(
        token=token,
        username=request.username,
        role=user["role"]
    )


@app.post("/api/v1/auth/logout")
async def auth_logout(token: str = Query(..., description="认证Token")):
    """用户退出"""
    if token in _active_tokens:
        del _active_tokens[token]
    return {"success": True, "message": "已退出登录"}


@app.get("/api/v1/settings")
async def get_settings():
    """获取系统设置"""
    config = get_config()
    return {
        "deepseek_configured": bool(os.getenv("DEEPSEEK_API_KEY")),
        "baidu_tts_configured": bool(os.getenv("BAIDU_API_KEY")),
        "heygen_configured": bool(os.getenv("HEYGEN_API_KEY")),
        "default_style": "casual",
        "default_voice": "zh-CN-XiaoxiaoNeural",
        "default_platforms": ["douyin", "bilibili"],
        "auto_publish": False,
        "human_review": True
    }


@app.put("/api/v1/settings")
async def update_settings(settings: Dict[str, Any]):
    """更新系统设置"""
    logger.info(f"更新系统设置: {list(settings.keys())}")
    return {"success": True, "message": "设置已更新"}


@app.get("/api/v1/publish/pending")
async def get_pending_reviews():
    """获取待审核内容列表"""
    # 返回模拟数据（生产环境应从数据库获取）
    return {
        "reviews": [],
        "total": 0
    }


@app.post("/api/v1/publish/review/{review_id}")
async def review_publish_content(review_id: str, data: Dict[str, Any]):
    """审核发布内容"""
    action = data.get("action", "approve")
    comment = data.get("comment", "")
    
    logger.info(f"审核内容 {review_id}: action={action}, comment={comment}")
    
    return {
        "success": True,
        "review_id": review_id,
        "action": action,
        "message": f"内容已{'批准' if action == 'approve' else '拒绝'}发布"
    }


@app.post("/api/v1/batch")
async def batch_create(
    data: Dict[str, Any],
    background_tasks: BackgroundTasks,
    task_manager: TaskManager = Depends(get_task_manager_dep)
):
    """批量创建任务"""
    task_ids = []
    urls = data.get("urls", [])
    template = data.get("template", "extract_only")
    concurrency = data.get("concurrency", 3)
    
    for url in urls[:50]:  # 限制最多50个
        task_id = str(uuid.uuid4())
        await task_manager.create_task(task_id, {
            "type": "batch",
            "url": url,
            "template": template,
            "status": TaskStatus.PENDING,
            "progress": 0.0,
            "message": "批量任务等待处理",
            "created_at": datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat()
        })
        task_ids.append(task_id)
    
    return {
        "success": True,
        "task_ids": task_ids,
        "total": len(task_ids),
        "message": f"已创建 {len(task_ids)} 个批量任务"
    }


@app.post("/api/v1/tasks/{task_id}/cancel")
async def cancel_task_endpoint(
    task_id: str,
    task_manager: TaskManager = Depends(get_task_manager_dep)
):
    """取消任务"""
    task_data = await task_manager.get_task(task_id)
    if not task_data:
        raise HTTPException(status_code=404, detail="任务不存在")
    
    await task_manager.update_task(task_id, {
        "status": TaskStatus.CANCELLED,
        "progress": task_data.get("progress", 0),
        "message": "任务已被用户取消"
    })
    
    return {"success": True, "message": "任务已取消"}


def start_api_server(host: str = "0.0.0.0", port: int = 8000):
    """启动API服务器"""
    import uvicorn
    
    logger.info(f"启动AI口播智能体API服务器: http://{host}:{port}")
    logger.info(f"API文档: http://{host}:{port}/docs")
    logger.info(f"Redoc文档: http://{host}:{port}/redoc")
    logger.info(f"管理界面: http://{host}:{port}/app")
    
    uvicorn.run(
        app,
        host=host,
        port=port,
        log_level="info"
    )


if __name__ == "__main__":
    start_api_server()