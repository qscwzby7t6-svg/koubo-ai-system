#!/usr/bin/env python3
"""
智能体商业系统 - HyperFrames 核心集成
======================================

集成三种视频处理范式，形成完整的视频能力矩阵：
1. **生成模式** (Video-Use): AI生成视频，从零创建内容
2. **剪辑模式** (Wav2Lip): 音视频合成，对口型等后处理
3. **模板模式** (HyperFrames): HTML模板渲染，专业视频制作

系统特点：
- 统一接口：三种模式通过统一的API调用
- 自动化工作流：完整的视频处理流水线
- 技能集成：集成了HyperFrames完整的AI Agent Skills系统
- 生产就绪：错误处理、日志记录、性能监控
"""

import os
import sys
import json
import logging
import argparse
from pathlib import Path
from typing import Dict, List, Optional, Any, Union
from datetime import datetime

# 添加项目路径
sys.path.insert(0, str(Path(__file__).parent / "src"))

# 导入各个组件
try:
    from src.hyperframes.render_engine import HyperFramesRenderEngine
    from src.hyperframes.skills_manager import HyperFramesSkillsManager, SkillType, SkillPromptBuilder
    from src.video_use_adapter import VideoUseAdapter
    from src.wav2lip_integration import Wav2LipIntegration
    from src.common.config import Config
except ImportError as e:
    print(f"⚠️  部分模块导入失败: {e}")
    print("尝试导入核心模块...")
    # 尝试导入最小核心模块
    try:
        from src.hyperframes.render_engine import HyperFramesRenderEngine
        from src.hyperframes.skills_manager import HyperFramesSkillsManager, SkillType
        print("✅ 核心模块导入成功")
    except ImportError as e2:
        print(f"❌ 核心模块导入失败: {e2}")
        print("请运行: pip install -r requirements_hyperframes.txt")

logger = logging.getLogger(__name__)


class VideoProcessingMode:
    """视频处理模式枚举"""
    GENERATE = "generate"     # 生成模式: AI生成视频
    EDIT = "edit"             # 剪辑模式: 音视频合成
    TEMPLATE = "template"     # 模板模式: HTML渲染
    HYBRID = "hybrid"         # 混合模式: 结合多种技术


class CommercialHyperFramesSystem:
    """商业系统主类 - 集成三种视频处理范式"""
    
    def __init__(self, config_path: Optional[str] = None):
        """
        初始化商业系统
        
        Args:
            config_path: 配置文件路径
        """
        self.config = self._load_config(config_path)
        self.setup_logging()
        
        logger.info("🚀 初始化智能体商业系统 - HyperFrames 集成版")
        logger.info(f"   版本: v5.0.0 (HyperFrames 集成增强)")
        logger.info(f"   模式: {self.config.get('mode', 'production')}")
        
        # 初始化各个子系统
        self._init_subsystems()
        
        # 创建输出目录
        self._create_output_directories()
        
        logger.info("✅ 商业系统初始化完成")
    
    def _load_config(self, config_path: Optional[str] = None) -> Dict[str, Any]:
        """加载配置"""
        default_config = {
            "mode": "development",
            "output_dir": "./outputs",
            "temp_dir": "./temp",
            "log_level": "INFO",
            "hyperframes_path": "/workspace/hyperframes-integration",
            "video_use_enabled": True,
            "wav2lip_enabled": True,
            "hyperframes_enabled": True,
            "cache_enabled": True,
            "parallel_processing": True,
            "quality": "high",
            "max_video_duration": 300,  # 5分钟
            "supported_formats": ["mp4", "mov", "webm"],
            "default_resolution": "1920x1080"
        }
        
        if config_path and Path(config_path).exists():
            try:
                with open(config_path, 'r', encoding='utf-8') as f:
                    user_config = json.load(f)
                default_config.update(user_config)
                logger.info(f"✅ 加载配置文件: {config_path}")
            except Exception as e:
                logger.warning(f"⚠️  配置文件加载失败，使用默认配置: {e}")
        
        return default_config
    
    def setup_logging(self):
        """设置日志系统"""
        log_dir = Path(self.config['output_dir']) / "logs"
        log_dir.mkdir(parents=True, exist_ok=True)
        
        log_file = log_dir / f"system_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
        
        logging.basicConfig(
            level=getattr(logging, self.config['log_level']),
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_file, encoding='utf-8'),
                logging.StreamHandler()
            ]
        )
        
        logger.info(f"📝 日志系统已配置，日志文件: {log_file}")
    
    def _init_subsystems(self):
        """初始化各个子系统"""
        try:
            # 1. HyperFrames 渲染引擎
            if self.config.get('hyperframes_enabled', True):
                logger.info("🔄 初始化 HyperFrames 渲染引擎...")
                self.hyperframes_engine = HyperFramesRenderEngine(
                    hyperframes_path=self.config.get('hyperframes_path')
                )
                logger.info("✅ HyperFrames 渲染引擎已就绪")
            
            # 2. HyperFrames 技能管理器
            logger.info("🔄 初始化 HyperFrames 技能管理器...")
            self.skills_manager = HyperFramesSkillsManager()
            logger.info(f"✅ 技能管理器已就绪，加载了 {len(self.skills_manager.skills)} 个技能")
            
            # 3. Video-Use 适配器（如果可用）
            if self.config.get('video_use_enabled', True):
                try:
                    logger.info("🔄 初始化 Video-Use 适配器...")
                    self.video_use_adapter = VideoUseAdapter()
                    logger.info("✅ Video-Use 适配器已就绪")
                except Exception as e:
                    logger.warning(f"⚠️  Video-Use 适配器初始化失败: {e}")
                    self.video_use_adapter = None
            
            # 4. Wav2Lip 集成（如果可用）
            if self.config.get('wav2lip_enabled', True):
                try:
                    logger.info("🔄 初始化 Wav2Lip 集成...")
                    self.wav2lip_integration = Wav2LipIntegration()
                    logger.info("✅ Wav2Lip 集成已就绪")
                except Exception as e:
                    logger.warning(f"⚠️  Wav2Lip 集成初始化失败: {e}")
                    self.wav2lip_integration = None
            
            logger.info("🎯 所有子系统初始化完成")
            
        except Exception as e:
            logger.error(f"❌ 子系统初始化失败: {e}")
            raise
    
    def _create_output_directories(self):
        """创建输出目录"""
        dirs = [
            self.config['output_dir'],
            Path(self.config['output_dir']) / "videos",
            Path(self.config['output_dir']) / "templates",
            Path(self.config['output_dir']) / "logs",
            Path(self.config['output_dir']) / "cache",
            Path(self.config['output_dir']) / "assets",
            self.config['temp_dir']
        ]
        
        for directory in dirs:
            Path(directory).mkdir(parents=True, exist_ok=True)
        
        logger.info(f"📁 输出目录已创建: {self.config['output_dir']}")
    
    def process_video(self, 
                     mode: str,
                     input_data: Union[str, Dict, Path],
                     output_path: Optional[str] = None,
                     **kwargs) -> Dict[str, Any]:
        """
        处理视频 - 主入口点
        
        Args:
            mode: 处理模式 (generate/edit/template/hybrid)
            input_data: 输入数据，可以是：
                       - 字符串: 文本描述、HTML代码、文件路径
                       - 字典: JSON数据、配置参数
                       - Path: 文件路径
            output_path: 输出文件路径，可选
            **kwargs: 其他参数
        
        Returns:
            Dict: 处理结果
        """
        logger.info(f"🎬 开始视频处理，模式: {mode}")
        logger.info(f"   输入数据: {input_data}")
        
        start_time = datetime.now()
        
        try:
            # 根据模式选择处理方法
            if mode == VideoProcessingMode.GENERATE:
                result = self._process_generate_mode(input_data, output_path, **kwargs)
            elif mode == VideoProcessingMode.EDIT:
                result = self._process_edit_mode(input_data, output_path, **kwargs)
            elif mode == VideoProcessingMode.TEMPLATE:
                result = self._process_template_mode(input_data, output_path, **kwargs)
            elif mode == VideoProcessingMode.HYBRID:
                result = self._process_hybrid_mode(input_data, output_path, **kwargs)
            else:
                raise ValueError(f"不支持的模式: {mode}")
            
            # 计算处理时间
            processing_time = (datetime.now() - start_time).total_seconds()
            result['processing_time'] = processing_time
            result['mode'] = mode
            
            logger.info(f"✅ 视频处理完成，用时: {processing_time:.2f}秒")
            logger.info(f"   输出路径: {result.get('output_path', '未指定')}")
            
            return result
            
        except Exception as e:
            logger.error(f"❌ 视频处理失败: {e}", exc_info=True)
            
            return {
                'success': False,
                'error': str(e),
                'mode': mode,
                'processing_time': (datetime.now() - start_time).total_seconds()
            }
    
    def _process_generate_mode(self, input_data, output_path, **kwargs) -> Dict[str, Any]:
        """处理生成模式"""
        if not hasattr(self, 'video_use_adapter') or self.video_use_adapter is None:
            return {
                'success': False,
                'error': 'Video-Use 适配器不可用',
                'suggestion': '请检查video_use_enabled配置或安装Video-Use模块'
            }
        
        # 调用 Video-Use 适配器
        result = self.video_use_adapter.generate_video(input_data, output_path, **kwargs)
        
        return {
            'success': True,
            'mode': 'generate',
            'engine': 'video-use',
            'output_path': result.get('output_path'),
            'metadata': result
        }
    
    def _process_edit_mode(self, input_data, output_path, **kwargs) -> Dict[str, Any]:
        """处理剪辑模式"""
        if not hasattr(self, 'wav2lip_integration') or self.wav2lip_integration is None:
            return {
                'success': False,
                'error': 'Wav2Lip 集成不可用',
                'suggestion': '请检查wav2lip_enabled配置或安装Wav2Lip模块'
            }
        
        # 调用 Wav2Lip 集成
        result = self.wav2lip_integration.process_video(input_data, output_path, **kwargs)
        
        return {
            'success': True,
            'mode': 'edit',
            'engine': 'wav2lip',
            'output_path': result.get('output_path'),
            'metadata': result
        }
    
    def _process_template_mode(self, input_data, output_path, **kwargs) -> Dict[str, Any]:
        """处理模板模式"""
        if not hasattr(self, 'hyperframes_engine'):
            return {
                'success': False,
                'error': 'HyperFrames 渲染引擎不可用',
                'suggestion': '请检查hyperframes_enabled配置'
            }
        
        # 生成输出路径
        if not output_path:
            output_name = kwargs.get('output_name', f'video_{datetime.now().strftime("%Y%m%d_%H%M%S")}.mp4')
            output_path = Path(self.config['output_dir']) / "videos" / output_name
        
        # 处理输入数据
        if isinstance(input_data, str):
            # 如果是HTML文件路径
            if Path(input_data).exists() and input_data.endswith('.html'):
                html_path = Path(input_data)
            else:
                # 如果是HTML代码，写入临时文件
                temp_file = Path(self.config['temp_dir']) / f'temp_{datetime.now().strftime("%H%M%S")}.html'
                temp_file.write_text(input_data, encoding='utf-8')
                html_path = temp_file
        elif isinstance(input_data, dict):
            # 如果是数据字典，创建模板
            template_path = self.skills_manager.create_template(
                template_name=kwargs.get('template_name', 'data_video'),
                template_data=input_data
            )
            html_path = template_path
        else:
            raise ValueError(f"不支持的输入数据类型: {type(input_data)}")
        
        # 使用 HyperFrames 渲染
        result = self.hyperframes_engine.render_template(
            html_path=str(html_path),
            output_path=str(output_path),
            **kwargs
        )
        
        return {
            'success': True,
            'mode': 'template',
            'engine': 'hyperframes',
            'input_html': str(html_path),
            'output_path': str(output_path),
            'render_result': result
        }
    
    def _process_hybrid_mode(self, input_data, output_path, **kwargs) -> Dict[str, Any]:
        """处理混合模式 - 结合多种技术"""
        logger.info("🔄 混合模式处理开始...")
        
        # 解析输入数据
        if isinstance(input_data, dict):
            steps = input_data.get('steps', [])
            pipeline_config = input_data.get('config', {})
        else:
            steps = kwargs.get('steps', [])
            pipeline_config = kwargs
        
        if not steps:
            return {
                'success': False,
                'error': '混合模式需要指定处理步骤',
                'example': {'steps': [{'mode': 'generate', 'input': '文本描述'}, {'mode': 'edit', 'input': 'audio_path'}]}
            }
        
        intermediate_results = []
        current_input = None
        
        for i, step in enumerate(steps):
            step_mode = step.get('mode')
            step_input = step.get('input') or current_input
            
            logger.info(f"  步骤 {i+1}/{len(steps)}: {step_mode}")
            
            # 执行单个步骤
            step_result = self.process_video(
                mode=step_mode,
                input_data=step_input,
                output_path=kwargs.get(f'step_{i}_output'),
                **{**pipeline_config, **step.get('params', {})}
            )
            
            if not step_result.get('success'):
                return {
                    'success': False,
                    'error': f'步骤 {i+1} 失败: {step_result.get("error")}',
                    'failed_step': i,
                    'step_mode': step_mode,
                    'intermediate_results': intermediate_results
                }
            
            intermediate_results.append(step_result)
            
            # 更新当前输入为输出路径（如果存在）
            if step_result.get('output_path'):
                current_input = step_result['output_path']
        
        # 最终结果
        return {
            'success': True,
            'mode': 'hybrid',
            'steps': len(steps),
            'intermediate_results': intermediate_results,
            'final_output': intermediate_results[-1].get('output_path') if intermediate_results else None
        }
    
    def execute_skill(self, skill_name: str, **kwargs) -> Dict[str, Any]:
        """执行技能"""
        logger.info(f"🎯 执行技能: {skill_name}")
        
        try:
            result = self.skills_manager.execute_skill(skill_name, **kwargs)
            
            if result.get('success'):
                logger.info(f"✅ 技能执行成功: {skill_name}")
            else:
                logger.warning(f"⚠️  技能执行失败: {skill_name} - {result.get('error')}")
            
            return result
            
        except Exception as e:
            logger.error(f"❌ 技能执行异常: {skill_name} - {e}")
            
            return {
                'success': False,
                'error': str(e),
                'skill': skill_name
            }
    
    def list_available_skills(self, filter_type: Optional[str] = None) -> List[Dict[str, Any]]:
        """列出可用技能"""
        if filter_type:
            try:
                skill_type = SkillType(filter_type)
                skills = self.skills_manager.list_skills(skill_type)
            except ValueError:
                skills = [s for s in self.skills_manager.list_skills() if filter_type in s['name']]
        else:
            skills = self.skills_manager.list_skills()
        
        return skills
    
    def create_custom_template(self, template_config: Dict[str, Any]) -> Dict[str, Any]:
        """创建自定义模板"""
        logger.info("🎨 创建自定义模板")
        
        try:
            template_name = template_config.get('name', f'template_{datetime.now().strftime("%H%M%S")}')
            template_type = template_config.get('type', 'general')
            template_data = template_config.get('data', {})
            
            # 创建模板
            template_path = self.skills_manager.create_template(
                template_name=template_name,
                template_data={**template_data, 'type': template_type}
            )
            
            # 预览模板（可选）
            preview_html = None
            if template_config.get('preview', False):
                preview_path = self.generate_preview(template_path)
                preview_html = preview_path.read_text(encoding='utf-8') if preview_path.exists() else None
            
            return {
                'success': True,
                'template_name': template_name,
                'template_path': str(template_path),
                'preview': preview_html,
                'file_size': template_path.stat().st_size
            }
            
        except Exception as e:
            logger.error(f"❌ 模板创建失败: {e}")
            
            return {
                'success': False,
                'error': str(e),
                'template_config': template_config
            }
    
    def generate_preview(self, template_path: Union[str, Path]) -> Optional[Path]:
        """生成模板预览"""
        try:
            template_path = Path(template_path)
            
            # 创建预览HTML
            preview_path = Path(self.config['temp_dir']) / f'preview_{template_path.stem}.html'
            
            # 简单复制或添加预览标记
            content = template_path.read_text(encoding='utf-8')
            
            # 添加预览标题和样式
            preview_content = content.replace(
                '</head>',
                '''
    <style>
        .preview-banner {
            position: fixed;
            top: 10px;
            right: 10px;
            background: rgba(0,0,0,0.8);
            color: white;
            padding: 10px 15px;
            border-radius: 5px;
            font-size: 14px;
            z-index: 1000;
        }
    </style>
    <div class="preview-banner">
        🎬 HyperFrames 模板预览
        <br>
        <small>实时渲染预览</small>
    </div>
</head>
'''
            )
            
            preview_path.write_text(preview_content, encoding='utf-8')
            
            logger.info(f"✅ 预览生成成功: {preview_path}")
            return preview_path
            
        except Exception as e:
            logger.warning(f"⚠️  预览生成失败: {e}")
            return None
    
    def batch_process(self, tasks: List[Dict[str, Any]], parallel: bool = True) -> List[Dict[str, Any]]:
        """批量处理任务"""
        logger.info(f"📦 批量处理开始，任务数: {len(tasks)}, 并行: {parallel}")
        
        results = []
        
        if parallel and self.config.get('parallel_processing', True):
            # 简单实现：顺序处理（真实环境可使用线程池）
            for i, task in enumerate(tasks):
                logger.info(f"  处理任务 {i+1}/{len(tasks)}")
                result = self.process_video(**task)
                results.append(result)
        else:
            # 顺序处理
            for i, task in enumerate(tasks):
                logger.info(f"  处理任务 {i+1}/{len(tasks)}")
                result = self.process_video(**task)
                results.append(result)
        
        # 统计结果
        successful = sum(1 for r in results if r.get('success'))
        failed = len(results) - successful
        
        logger.info(f"📊 批量处理完成，成功: {successful}, 失败: {failed}")
        
        return results
    
    def get_system_status(self) -> Dict[str, Any]:
        """获取系统状态"""
        status = {
            'system': {
                'version': 'v5.0.0 (HyperFrames 集成增强)',
                'mode': self.config.get('mode'),
                'output_dir': self.config.get('output_dir'),
                'log_level': self.config.get('log_level')
            },
            'modules': {
                'hyperframes': {
                    'enabled': self.config.get('hyperframes_enabled', True),
                    'available': hasattr(self, 'hyperframes_engine'),
                    'skills_count': len(self.skills_manager.skills) if hasattr(self, 'skills_manager') else 0
                },
                'video_use': {
                    'enabled': self.config.get('video_use_enabled', True),
                    'available': hasattr(self, 'video_use_adapter') and self.video_use_adapter is not None
                },
                'wav2lip': {
                    'enabled': self.config.get('wav2lip_enabled', True),
                    'available': hasattr(self, 'wav2lip_integration') and self.wav2lip_integration is not None
                }
            },
            'resources': {
                'output_dir': str(Path(self.config['output_dir']).absolute()),
                'temp_dir': str(Path(self.config['temp_dir']).absolute()),
                'hyperframes_path': str(Path(self.config.get('hyperframes_path', '')).absolute())
            },
            'timestamp': datetime.now().isoformat()
        }
        
        # 检查目录存在性
        resources_copy = status['resources'].copy()
        for dir_key, dir_path in resources_copy.items():
            if dir_path and Path(dir_path).exists():
                status['resources'][f'{dir_key}_exists'] = True
            else:
                status['resources'][f'{dir_key}_exists'] = False
        
        return status
    
    def shutdown(self):
        """关闭系统，清理资源"""
        logger.info("🔴 系统正在关闭...")
        
        # 清理临时文件
        temp_dir = Path(self.config['temp_dir'])
        if temp_dir.exists():
            # 只删除超过1小时的临时文件
            for temp_file in temp_dir.glob("*"):
                if temp_file.is_file():
                    file_age = datetime.now().timestamp() - temp_file.stat().st_mtime
                    if file_age > 3600:  # 1小时
                        try:
                            temp_file.unlink()
                            logger.debug(f"🗑️  清理临时文件: {temp_file.name}")
                        except:
                            pass
        
        logger.info("✅ 系统已安全关闭")


def main():
    """命令行入口点"""
    parser = argparse.ArgumentParser(description="智能体商业系统 - HyperFrames 集成版")
    parser.add_argument("--config", "-c", help="配置文件路径")
    parser.add_argument("--mode", "-m", choices=["generate", "edit", "template", "hybrid"], 
                       help="视频处理模式")
    parser.add_argument("--input", "-i", help="输入数据（文件路径或JSON字符串）")
    parser.add_argument("--output", "-o", help="输出文件路径")
    parser.add_argument("--skill", "-s", help="执行技能名称")
    parser.add_argument("--list-skills", action="store_true", help="列出所有可用技能")
    parser.add_argument("--status", action="store_true", help="显示系统状态")
    parser.add_argument("--create-template", help="创建模板（JSON配置）")
    parser.add_argument("--batch", help="批量处理任务文件（JSON）")
    parser.add_argument("--verbose", "-v", action="store_true", help="详细输出")
    
    args = parser.parse_args()
    
    # 设置日志级别
    log_level = "DEBUG" if args.verbose else "INFO"
    
    try:
        # 初始化系统
        system = CommercialHyperFramesSystem(config_path=args.config)
        
        # 覆盖日志级别
        if args.verbose:
            logging.getLogger().setLevel(logging.DEBUG)
        
        # 执行不同操作
        if args.list_skills:
            print("📋 可用技能列表:")
            skills = system.list_available_skills()
            for skill in skills[:20]:  # 限制显示数量
                print(f"  🚀 {skill['name']}: {skill['description'][:60]}...")
            print(f"\n  总计 {len(skills)} 个技能")
        
        elif args.status:
            status = system.get_system_status()
            print("📊 系统状态:")
            print(json.dumps(status, indent=2, ensure_ascii=False))
        
        elif args.create_template:
            try:
                template_config = json.loads(args.create_template)
                result = system.create_custom_template(template_config)
                print("🎨 模板创建结果:")
                print(json.dumps(result, indent=2, ensure_ascii=False))
            except json.JSONDecodeError:
                print("❌ 模板配置必须是有效的JSON格式")
        
        elif args.skill:
            # 执行技能
            skill_kwargs = {}
            if args.input:
                try:
                    skill_kwargs = json.loads(args.input)
                except:
                    skill_kwargs = {'input': args.input}
            
            result = system.execute_skill(args.skill, **skill_kwargs)
            print(f"🎯 技能执行结果 ({args.skill}):")
            print(json.dumps(result, indent=2, ensure_ascii=False))
        
        elif args.batch:
            try:
                with open(args.batch, 'r', encoding='utf-8') as f:
                    tasks = json.load(f)
                
                if not isinstance(tasks, list):
                    print("❌ 批量任务文件必须是任务列表")
                    return
                
                results = system.batch_process(tasks)
                print(f"📦 批量处理完成，共 {len(results)} 个任务")
                
                successful = sum(1 for r in results if r.get('success'))
                print(f"   成功: {successful}, 失败: {len(results) - successful}")
                
                # 保存结果
                output_file = Path(args.output or system.config['output_dir']) / "batch_results.json"
                with open(output_file, 'w', encoding='utf-8') as f:
                    json.dump(results, f, indent=2, ensure_ascii=False)
                
                print(f"   详细结果已保存至: {output_file}")
                
            except Exception as e:
                print(f"❌ 批量处理失败: {e}")
        
        elif args.mode and args.input:
            # 处理单个视频
            # 解析输入数据
            input_data = args.input
            try:
                # 尝试解析为JSON
                input_data = json.loads(args.input)
            except:
                # 如果是文件路径
                if Path(args.input).exists():
                    input_data = args.input
            
            result = system.process_video(
                mode=args.mode,
                input_data=input_data,
                output_path=args.output
            )
            
            print(f"🎬 视频处理结果 ({args.mode}):")
            print(json.dumps(result, indent=2, ensure_ascii=False))
            
            if result.get('success') and result.get('output_path'):
                print(f"\n✅ 视频已生成: {result['output_path']}")
        
        else:
            # 交互模式
            print("🤖 智能体商业系统 - HyperFrames 集成版")
            print("=" * 60)
            print("可用命令:")
            print("  1. 列出技能: python main_commercial_hyperframes.py --list-skills")
            print("  2. 处理视频: python main_commercial_hyperframes.py --mode <mode> --input <input>")
            print("  3. 执行技能: python main_commercial_hyperframes.py --skill <name>")
            print("  4. 查看状态: python main_commercial_hyperframes.py --status")
            print("  5. 批量处理: python main_commercial_hyperframes.py --batch <tasks.json>")
            print()
            print("示例:")
            print("  生成视频: python main_commercial_hyperframes.py --mode generate --input '一只猫在跳舞'")
            print("  模板渲染: python main_commercial_hyperframes.py --mode template --input template.html")
            print("  执行技能: python main_commercial_hyperframes.py --skill hyperframes --input '{\"html_path\":\"test.html\"}'")
        
        # 关闭系统
        system.shutdown()
        
    except Exception as e:
        print(f"❌ 系统错误: {e}")
        if args.verbose:
            import traceback
            traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()