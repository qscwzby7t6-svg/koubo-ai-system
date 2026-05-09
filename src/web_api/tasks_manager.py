"""任务管理器 - 管理后台任务状态"""

import asyncio
import json
import time
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Dict, Any, Optional, List, Tuple
from collections import OrderedDict

from loguru import logger


class TaskStatus(str, Enum):
    """任务状态枚举"""
    PENDING = "pending"      # 等待中
    PROCESSING = "processing" # 处理中
    COMPLETED = "completed"  # 已完成
    FAILED = "failed"        # 失败
    CANCELLED = "cancelled"  # 已取消


class TaskManager:
    """任务管理器"""
    
    def __init__(self, max_tasks: int = 1000, task_ttl: int = 86400):
        """
        初始化任务管理器
        
        Args:
            max_tasks: 最大任务数
            task_ttl: 任务生存时间（秒，默认24小时）
        """
        self.tasks: Dict[str, Dict[str, Any]] = {}
        self.max_tasks = max_tasks
        self.task_ttl = task_ttl
        self.lock = asyncio.Lock()
        
        # 任务存储目录
        self.storage_dir = Path(__file__).parent.parent.parent / "outputs" / ".tasks"
        self.storage_dir.mkdir(parents=True, exist_ok=True)
        
        logger.info(f"任务管理器初始化完成，最大任务数: {max_tasks}, TTL: {task_ttl}秒")
    
    async def create_task(self, task_id: str, task_data: Dict[str, Any]) -> bool:
        """
        创建新任务
        
        Args:
            task_id: 任务ID
            task_data: 任务数据
            
        Returns:
            是否创建成功
        """
        async with self.lock:
            # 清理过期任务
            await self._cleanup_expired_tasks()
            
            # 检查是否达到最大任务数
            if len(self.tasks) >= self.max_tasks:
                logger.warning(f"达到最大任务数限制: {self.max_tasks}")
                # 尝试清理一些已完成的任务
                await self._cleanup_old_completed_tasks()
                
                if len(self.tasks) >= self.max_tasks:
                    logger.error("无法创建新任务，任务队列已满")
                    return False
            
            # 设置默认值
            task_data["task_id"] = task_id
            task_data.setdefault("status", TaskStatus.PENDING)
            task_data.setdefault("progress", 0.0)
            task_data.setdefault("created_at", datetime.now().isoformat())
            task_data.setdefault("updated_at", datetime.now().isoformat())
            
            # 存储任务
            self.tasks[task_id] = task_data
            
            # 保存到磁盘
            await self._save_task_to_disk(task_id, task_data)
            
            logger.info(f"创建任务: {task_id}, 类型: {task_data.get('type', 'unknown')}")
            return True
    
    async def get_task(self, task_id: str) -> Optional[Dict[str, Any]]:
        """
        获取任务详情
        
        Args:
            task_id: 任务ID
            
        Returns:
            任务数据，如果不存在则返回None
        """
        # 首先从内存中获取
        task_data = self.tasks.get(task_id)
        
        # 如果内存中没有，尝试从磁盘加载
        if task_data is None:
            task_data = await self._load_task_from_disk(task_id)
            if task_data:
                self.tasks[task_id] = task_data
        
        # 检查任务是否过期
        if task_data and await self._is_task_expired(task_data):
            logger.info(f"任务 {task_id} 已过期，自动清理")
            await self.delete_task(task_id)
            return None
        
        return task_data
    
    async def update_task(self, task_id: str, updates: Dict[str, Any]) -> bool:
        """
        更新任务状态
        
        Args:
            task_id: 任务ID
            updates: 更新数据
            
        Returns:
            是否更新成功
        """
        async with self.lock:
            task_data = await self.get_task(task_id)
            if not task_data:
                logger.warning(f"更新失败，任务不存在: {task_id}")
                return False
            
            # 更新数据
            for key, value in updates.items():
                if key not in ["task_id", "created_at"]:  # 这些字段不可更新
                    task_data[key] = value
            
            # 更新更新时间
            task_data["updated_at"] = datetime.now().isoformat()
            
            # 保存到磁盘
            await self._save_task_to_disk(task_id, task_data)
            
            logger.debug(f"更新任务: {task_id}, 状态: {task_data.get('status')}, 进度: {task_data.get('progress')}%")
            return True
    
    async def delete_task(self, task_id: str) -> bool:
        """
        删除任务
        
        Args:
            task_id: 任务ID
            
        Returns:
            是否删除成功
        """
        async with self.lock:
            # 从内存中删除
            if task_id in self.tasks:
                del self.tasks[task_id]
            
            # 从磁盘中删除
            task_file = self.storage_dir / f"{task_id}.json"
            if task_file.exists():
                try:
                    task_file.unlink()
                except Exception as e:
                    logger.error(f"删除任务文件失败: {task_id}, {e}")
            
            logger.info(f"删除任务: {task_id}")
            return True
    
    async def list_tasks(self, 
                        status: Optional[str] = None,
                        task_type: Optional[str] = None,
                        limit: int = 50) -> List[Tuple[str, Dict[str, Any]]]:
        """
        列出任务
        
        Args:
            status: 过滤状态
            task_type: 过滤任务类型
            limit: 返回数量限制
            
        Returns:
            任务列表 [(task_id, task_data), ...]
        """
        # 从磁盘加载所有任务到内存
        await self._load_all_tasks_from_disk()
        
        # 过滤任务
        filtered_tasks = []
        
        for task_id, task_data in self.tasks.items():
            # 检查过期
            if await self._is_task_expired(task_data):
                await self.delete_task(task_id)
                continue
            
            # 状态过滤
            if status and task_data.get("status") != status:
                continue
            
            # 类型过滤
            if task_type and task_data.get("type") != task_type:
                continue
            
            filtered_tasks.append((task_id, task_data))
        
        # 按创建时间排序（最新的在前）
        filtered_tasks.sort(key=lambda x: x[1].get("created_at", ""), reverse=True)
        
        # 限制数量
        return filtered_tasks[:limit]
    
    async def cleanup(self) -> int:
        """
        清理过期和已完成的任务
        
        Returns:
            清理的任务数量
        """
        async with self.lock:
            count = 0
            
            # 清理过期任务
            task_ids = list(self.tasks.keys())
            for task_id in task_ids:
                task_data = self.tasks[task_id]
                if await self._is_task_expired(task_data):
                    await self.delete_task(task_id)
                    count += 1
            
            logger.info(f"任务清理完成，清理了 {count} 个任务")
            return count
    
    async def get_statistics(self) -> Dict[str, Any]:
        """
        获取任务统计信息
        
        Returns:
            统计信息
        """
        # 从磁盘加载所有任务到内存
        await self._load_all_tasks_from_disk()
        
        # 统计
        total = len(self.tasks)
        stats = {
            "total": total,
            "by_status": {},
            "by_type": {},
            "recent_24h": 0,
            "avg_duration": 0.0
        }
        
        # 按状态统计
        for task_data in self.tasks.values():
            status = task_data.get("status", "unknown")
            stats["by_status"][status] = stats["by_status"].get(status, 0) + 1
            
            task_type = task_data.get("type", "unknown")
            stats["by_type"][task_type] = stats["by_type"].get(task_type, 0) + 1
            
            # 计算24小时内创建的任务
            created_at = datetime.fromisoformat(task_data.get("created_at", datetime.now().isoformat()))
            if (datetime.now() - created_at).total_seconds() <= 86400:
                stats["recent_24h"] += 1
        
        # 计算平均处理时长（仅计算已完成的任务）
        completed_tasks = [t for t in self.tasks.values() if t.get("status") == TaskStatus.COMPLETED]
        if completed_tasks:
            durations = []
            for task in completed_tasks:
                created_at = datetime.fromisoformat(task.get("created_at", datetime.now().isoformat()))
                updated_at = datetime.fromisoformat(task.get("updated_at", datetime.now().isoformat()))
                durations.append((updated_at - created_at).total_seconds())
            
            stats["avg_duration"] = sum(durations) / len(durations)
        
        return stats
    
    # ========== 私有方法 ==========
    
    async def _cleanup_expired_tasks(self):
        """清理过期任务"""
        expired_tasks = []
        
        for task_id, task_data in list(self.tasks.items()):
            if await self._is_task_expired(task_data):
                expired_tasks.append(task_id)
        
        for task_id in expired_tasks:
            await self.delete_task(task_id)
        
        if expired_tasks:
            logger.info(f"清理了 {len(expired_tasks)} 个过期任务")
    
    async def _cleanup_old_completed_tasks(self, keep_last_n: int = 100):
        """清理旧的已完成任务，保留最近的N个"""
        # 获取所有已完成任务
        completed_tasks = []
        for task_id, task_data in self.tasks.items():
            if task_data.get("status") == TaskStatus.COMPLETED:
                created_at = datetime.fromisoformat(task_data.get("created_at", datetime.now().isoformat()))
                completed_tasks.append((task_id, created_at))
        
        # 按创建时间排序
        completed_tasks.sort(key=lambda x: x[1])
        
        # 删除旧的任务（保留最近的keep_last_n个）
        to_delete = completed_tasks[:-keep_last_n] if len(completed_tasks) > keep_last_n else []
        
        for task_id, _ in to_delete:
            await self.delete_task(task_id)
        
        if to_delete:
            logger.info(f"清理了 {len(to_delete)} 个旧的已完成任务，保留了 {min(len(completed_tasks), keep_last_n)} 个")
    
    async def _is_task_expired(self, task_data: Dict[str, Any]) -> bool:
        """检查任务是否过期"""
        updated_at_str = task_data.get("updated_at", datetime.now().isoformat())
        
        try:
            updated_at = datetime.fromisoformat(updated_at_str)
            age_seconds = (datetime.now() - updated_at).total_seconds()
            return age_seconds > self.task_ttl
        except:
            return False
    
    async def _save_task_to_disk(self, task_id: str, task_data: Dict[str, Any]):
        """保存任务到磁盘"""
        try:
            task_file = self.storage_dir / f"{task_id}.json"
            with open(task_file, "w", encoding="utf-8") as f:
                json.dump(task_data, f, ensure_ascii=False, indent=2)
        except Exception as e:
            logger.error(f"保存任务到磁盘失败: {task_id}, {e}")
    
    async def _load_task_from_disk(self, task_id: str) -> Optional[Dict[str, Any]]:
        """从磁盘加载任务"""
        try:
            task_file = self.storage_dir / f"{task_id}.json"
            if not task_file.exists():
                return None
            
            with open(task_file, "r", encoding="utf-8") as f:
                task_data = json.load(f)
            
            # 检查是否过期
            if await self._is_task_expired(task_data):
                task_file.unlink()
                return None
            
            return task_data
        except Exception as e:
            logger.error(f"从磁盘加载任务失败: {task_id}, {e}")
            return None
    
    async def _load_all_tasks_from_disk(self):
        """从磁盘加载所有任务到内存"""
        try:
            for task_file in self.storage_dir.glob("*.json"):
                task_id = task_file.stem
                
                # 如果内存中已存在，跳过
                if task_id in self.tasks:
                    continue
                
                # 从磁盘加载
                task_data = await self._load_task_from_disk(task_id)
                if task_data:
                    self.tasks[task_id] = task_data
                
        except Exception as e:
            logger.error(f"加载所有任务失败: {e}")


# ========== 全局实例 ==========

_task_manager_instance: Optional[TaskManager] = None

def get_task_manager() -> TaskManager:
    """获取全局任务管理器实例"""
    global _task_manager_instance
    
    if _task_manager_instance is None:
        _task_manager_instance = TaskManager()
    
    return _task_manager_instance