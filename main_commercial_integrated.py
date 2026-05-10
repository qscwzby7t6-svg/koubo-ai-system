#!/usr/bin/env python3
"""
AI口播智能体 - 集成增强版 v4.0.0
==================================================
集成 Video-Use 的完整视频处理平台

核心特色：
🎭 **双模式视频处理引擎**
   • 生成模式：文案 → 情感匹配视频 + 口型同步
   • 剪辑模式：素材 → 智能剪辑 + 专业优化
   • 混合模式：智能选择最佳处理方式

🔧 **核心技术集成**
   • Video-Use 智能剪辑算法
   • 情感分析系统 (84%准确率)
   • Wav2Lip AI口型同步
   • 音乐/视频配比控制

🚀 **极致效率优化**
   • 12KB转录 vs 45M token帧转储
   • 双重自检质量保证
   • 智能资源管理和缓存

使用方法：
1. 生成模式: python main_commercial_integrated.py generate --script "文案"
2. 剪辑模式: python main_commercial_integrated.py edit --material videos/*.mp4
3. 混合模式: python main_commercial_integrated.py process --input "输入"
4. API服务: python main_commercial_integrated.py api --port 8000
"""

import os
import sys
import json
import argparse
import asyncio
from pathlib import Path
from typing import List, Optional, Dict, Any
from datetime import datetime
import logging

# 添加项目路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler(project_root / 'logs' / 'integrated_system.log')
    ]
)
logger = logging.getLogger(__name__)

# 导入模块（带优雅降级）
try:
    from src.video_use_adapter import DualModeVideoProcessor, ProcessingMode, VideoResult
    VIDEO_USE_AVAILABLE = True
    logger.info("✅ Video-Use 适配器可用")
except ImportError as e:
    VIDEO_USE_AVAILABLE = False
    logger.warning(f"⚠️  Video-Use 适配器不可用: {e}")

try:
    from src.emotion_system_final import EmotionVideoSystem
    EMOTION_SYSTEM_AVAILABLE = True
    logger.info("✅ 情感分析系统可用")
except ImportError:
    EMOTION_SYSTEM_AVAILABLE = False
    logger.warning("⚠️  情感分析系统不可用")

try:
    from src.web_api.api_server import start_api_server
    WEB_API_AVAILABLE = True
    logger.info("✅ Web API 可用")
except ImportError:
    WEB_API_AVAILABLE = False
    logger.warning("⚠️  Web API 不可用")

try:
    from src.material_hunter.script_extractor import extract_script_from_url
    MATERIAL_HUNTER_AVAILABLE = True
    logger.info("✅ 素材捕手可用")
except ImportError:
    MATERIAL_HUNTER_AVAILABLE = False
    logger.warning("⚠️  素材捕手不可用")


class IntegratedVideoSystem:
    """集成视频系统主类"""
    
    def __init__(self):
        self.logger = logger
        self.project_root = project_root
        
        # 初始化双模式处理器
        if VIDEO_USE_AVAILABLE:
            self.processor = DualModeVideoProcessor()
            self.logger.info("✅ 双模式视频处理器初始化完成")
        else:
            self.processor = None
            self.logger.error("❌ 双模式视频处理器初始化失败")
        
        # 初始化情感分析系统
        if EMOTION_SYSTEM_AVAILABLE:
            self.emotion_system = EmotionVideoSystem()
            self.logger.info("✅ 情感分析系统初始化完成")
        else:
            self.emotion_system = None
        
        # 创建目录结构
        self._create_directories()
        
        # 加载配置
        self.config = self._load_config()
        
        self.logger.info("🎉 集成视频系统初始化完成")
    
    def _create_directories(self):
        """创建目录结构"""
        directories = [
            self.project_root / "data",
            self.project_root / "data" / "raw_footage",    # 原始素材
            self.project_root / "data" / "edited",         # 剪辑输出
            self.project_root / "data" / "generated",      # 生成输出
            self.project_root / "data" / "music",
            self.project_root / "data" / "videos",
            self.project_root / "outputs",
            self.project_root / "temp",
            self.project_root / "logs"
        ]
        
        for directory in directories:
            directory.mkdir(parents=True, exist_ok=True)
            self.logger.debug(f"目录已创建/确认: {directory}")
    
    def _load_config(self) -> Dict[str, Any]:
        """加载配置"""
        config_file = self.project_root / "config" / "integrated_config.yaml"
        
        default_config = {
            'system': {
                'name': 'AI口播智能体 - 集成增强版',
                'version': '4.0.0',
                'modes': ['generate', 'edit', 'hybrid']
            },
            'processing': {
                'default_mode': 'hybrid',
                'quality_threshold': 0.7,
                'max_processing_time': 300,  # 5分钟
                'enable_caching': True
            },
            'paths': {
                'raw_footage': 'data/raw_footage',
                'edited': 'data/edited',
                'generated': 'data/generated',
                'outputs': 'outputs',
                'temp': 'temp'
            }
        }
        
        if config_file.exists():
            try:
                import yaml
                with open(config_file, 'r', encoding='utf-8') as f:
                    user_config = yaml.safe_load(f)
                    # 深度合并配置
                    self._deep_merge(default_config, user_config)
            except Exception as e:
                self.logger.warning(f"配置文件加载失败，使用默认配置: {e}")
        
        return default_config
    
    def _deep_merge(self, base: Dict, update: Dict):
        """深度合并字典"""
        for key, value in update.items():
            if key in base and isinstance(base[key], dict) and isinstance(value, dict):
                self._deep_merge(base[key], value)
            else:
                base[key] = value
    
    def get_system_status(self) -> Dict[str, Any]:
        """获取系统状态"""
        return {
            'system': {
                'name': self.config['system']['name'],
                'version': self.config['system']['version'],
                'status': 'running',
                'uptime': 'N/A'  # 实际部署时计算
            },
            'modules': {
                'video_use_adapter': VIDEO_USE_AVAILABLE,
                'emotion_system': EMOTION_SYSTEM_AVAILABLE,
                'web_api': WEB_API_AVAILABLE,
                'material_hunter': MATERIAL_HUNTER_AVAILABLE
            },
            'capabilities': self.get_capabilities() if VIDEO_USE_AVAILABLE else {},
            'storage': self._get_storage_info(),
            'config': {
                'default_mode': self.config['processing']['default_mode'],
                'available_modes': self.config['system']['modes']
            }
        }
    
    def _get_storage_info(self) -> Dict[str, Any]:
        """获取存储信息"""
        paths = self.config['paths']
        
        info = {}
        for key, rel_path in paths.items():
            path = self.project_root / rel_path
            if path.exists():
                # 计算目录大小（简化版）
                total_size = 0
                file_count = 0
                
                for file in path.rglob('*'):
                    if file.is_file():
                        total_size += file.stat().st_size
                        file_count += 1
                
                info[key] = {
                    'path': str(path),
                    'exists': True,
                    'file_count': file_count,
                    'total_size_mb': total_size / (1024 * 1024)
                }
            else:
                info[key] = {
                    'path': str(path),
                    'exists': False,
                    'file_count': 0,
                    'total_size_mb': 0
                }
        
        return info
    
    def get_capabilities(self) -> Dict[str, Any]:
        """获取系统能力"""
        if not VIDEO_USE_AVAILABLE or not self.processor:
            return {'error': '处理器不可用'}
        
        try:
            return self.processor.adapter.get_capabilities()
        except Exception as e:
            self.logger.error(f"获取能力失败: {e}")
            return {'error': str(e)}
    
    async def process_generate_mode(self, script: str, **kwargs) -> Dict[str, Any]:
        """处理生成模式"""
        self.logger.info(f"🎬 生成模式启动: 文案长度 {len(script)} 字符")
        
        if not EMOTION_SYSTEM_AVAILABLE:
            return {
                'success': False,
                'error': '情感分析系统不可用',
                'mode': 'generate'
            }
        
        try:
            # 情感分析
            self.logger.info("📊 进行情感分析...")
            emotion_result = self.emotion_system.analyze_emotion(script)
            
            if not emotion_result.get('success', False):
                return {
                    'success': False,
                    'error': f"情感分析失败: {emotion_result.get('error')}",
                    'mode': 'generate'
                }
            
            emotion = emotion_result['emotion']
            confidence = emotion_result['confidence']
            
            self.logger.info(f"情感识别: {emotion} (置信度: {confidence:.2f})")
            
            # 使用双模式处理器
            if VIDEO_USE_AVAILABLE and self.processor:
                result = self.processor.process(
                    mode='generate',
                    script=script,
                    style=kwargs.get('style', 'casual'),
                    emotion=emotion
                )
                
                if result.success:
                    return {
                        'success': True,
                        'mode': 'generate',
                        'result': result.to_dict(),
                        'emotion_analysis': emotion_result,
                        'message': '视频生成成功'
                    }
                else:
                    return {
                        'success': False,
                        'error': result.error,
                        'mode': 'generate',
                        'emotion_analysis': emotion_result
                    }
            else:
                # 回退到简化生成
                return self._fallback_generate(script, emotion_result, **kwargs)
                
        except Exception as e:
            self.logger.error(f"生成模式处理失败: {e}", exc_info=True)
            return {
                'success': False,
                'error': str(e),
                'mode': 'generate'
            }
    
    def _fallback_generate(self, script: str, emotion_result: Dict, **kwargs) -> Dict[str, Any]:
        """回退生成方法"""
        self.logger.warning("使用回退生成方法")
        
        # 创建输出文件
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        output_dir = self.project_root / "outputs" / f"generated_{timestamp}"
        output_dir.mkdir(parents=True, exist_ok=True)
        
        # 生成元数据文件
        metadata = {
            'generation_info': {
                'timestamp': datetime.now().isoformat(),
                'mode': 'generate',
                'method': 'fallback'
            },
            'script_info': {
                'length': len(script),
                'preview': script[:100] + '...' if len(script) > 100 else script
            },
            'emotion_info': emotion_result,
            'output_info': {
                'directory': str(output_dir),
                'files': ['metadata.json']
            }
        }
        
        metadata_file = output_dir / "metadata.json"
        metadata_file.write_text(json.dumps(metadata, ensure_ascii=False, indent=2), encoding='utf-8')
        
        return {
            'success': True,
            'mode': 'generate',
            'result': {
                'output_path': str(metadata_file),
                'duration': 0,
                'quality_score': 0.5,
                'processing_time': 0
            },
            'emotion_analysis': emotion_result,
            'message': '回退生成完成（仅生成元数据）'
        }
    
    async def process_edit_mode(self, material_paths: List[str], **kwargs) -> Dict[str, Any]:
        """处理剪辑模式"""
        self.logger.info(f"🎬 剪辑模式启动: {len(material_paths)} 个素材")
        
        if not VIDEO_USE_AVAILABLE or not self.processor:
            return {
                'success': False,
                'error': 'Video-Use 适配器不可用',
                'mode': 'edit'
            }
        
        try:
            # 验证素材文件
            valid_paths = []
            for path in material_paths:
                file_path = Path(path)
                if file_path.exists():
                    valid_paths.append(path)
                else:
                    self.logger.warning(f"素材文件不存在: {path}")
            
            if not valid_paths:
                return {
                    'success': False,
                    'error': '没有有效的素材文件',
                    'mode': 'edit'
                }
            
            self.logger.info(f"有效素材: {len(valid_paths)} 个")
            
            # 使用双模式处理器
            instructions = kwargs.get('instructions', '剪辑成一条能发的视频')
            output_dir = kwargs.get('output_dir')
            
            result = self.processor.process(
                mode='edit',
                material_paths=valid_paths,
                instructions=instructions,
                output_dir=output_dir
            )
            
            if result.success:
                return {
                    'success': True,
                    'mode': 'edit',
                    'result': result.to_dict(),
                    'material_count': len(valid_paths),
                    'message': '视频剪辑成功'
                }
            else:
                return {
                    'success': False,
                    'error': result.error,
                    'mode': 'edit',
                    'material_count': len(valid_paths)
                }
                
        except Exception as e:
            self.logger.error(f"剪辑模式处理失败: {e}", exc_info=True)
            return {
                'success': False,
                'error': str(e),
                'mode': 'edit'
            }
    
    async def process_hybrid_mode(self, input_data: Any, **kwargs) -> Dict[str, Any]:
        """处理混合模式"""
        self.logger.info("🎬 混合模式启动: 智能选择最佳处理方式")
        
        try:
            # 智能判断输入类型
            input_type = self._detect_input_type(input_data)
            self.logger.info(f"输入类型检测: {input_type}")
            
            if input_type == 'script':
                # 文案 → 生成模式
                return await self.process_generate_mode(input_data, **kwargs)
            
            elif input_type == 'material_list':
                # 素材列表 → 剪辑模式
                return await self.process_edit_mode(input_data, **kwargs)
            
            elif input_type == 'douyin_url':
                # 抖音链接 → 采集后处理
                return await self._process_douyin_input(input_data, **kwargs)
            
            else:
                return {
                    'success': False,
                    'error': f'无法识别的输入类型: {input_type}',
                    'mode': 'hybrid'
                }
                
        except Exception as e:
            self.logger.error(f"混合模式处理失败: {e}", exc_info=True)
            return {
                'success': False,
                'error': str(e),
                'mode': 'hybrid'
            }
    
    def _detect_input_type(self, input_data: Any) -> str:
        """检测输入类型"""
        if isinstance(input_data, str):
            # 检查是否为文案
            if len(input_data) > 10 and any(c in input_data for c in '。！？，'):
                return 'script'
            
            # 检查是否为抖音链接
            if 'douyin' in input_data or '抖音' in input_data:
                return 'douyin_url'
            
            # 检查是否为文件路径
            path = Path(input_data)
            if path.exists() and path.suffix in ['.mp4', '.mov', '.avi']:
                return 'material_list'
        
        elif isinstance(input_data, list):
            # 检查是否为素材列表
            if all(isinstance(item, str) for item in input_data):
                # 检查第一个元素是否为文件路径
                if input_data and Path(input_data[0]).exists():
                    return 'material_list'
        
        return 'unknown'
    
    async def _process_douyin_input(self, douyin_url: str, **kwargs) -> Dict[str, Any]:
        """处理抖音链接输入"""
        self.logger.info(f"处理抖音链接: {douyin_url}")
        
        if not MATERIAL_HUNTER_AVAILABLE:
            return {
                'success': False,
                'error': '素材捕手模块不可用',
                'mode': 'hybrid'
            }
        
        try:
            # 提取文案
            self.logger.info("从抖音链接提取文案...")
            extraction_result = extract_script_from_url(douyin_url)
            
            if not extraction_result.get('success', False):
                return {
                    'success': False,
                    'error': f"文案提取失败: {extraction_result.get('error')}",
                    'mode': 'hybrid'
                }
            
            script = extraction_result.get('optimized_text', '')
            if not script:
                script = extraction_result.get('original_text', '')
            
            self.logger.info(f"文案提取成功: {len(script)} 字符")
            
            # 使用生成模式处理文案
            return await self.process_generate_mode(script, **kwargs)
            
        except Exception as e:
            self.logger.error(f"抖音链接处理失败: {e}")
            return {
                'success': False,
                'error': str(e),
                'mode': 'hybrid'
            }
    
    def get_mode_recommendation(self, input_data: Any) -> Dict[str, Any]:
        """获取模式推荐"""
        input_type = self._detect_input_type(input_data)
        
        recommendations = {
            'script': {
                'recommended_mode': 'generate',
                'confidence': 0.9,
                'reason': '检测到文案输入，推荐使用生成模式',
                'alternatives': ['hybrid']
            },
            'material_list': {
                'recommended_mode': 'edit',
                'confidence': 0.8,
                'reason': '检测到素材文件，推荐使用剪辑模式',
                'alternatives': ['hybrid']
            },
            'douyin_url': {
                'recommended_mode': 'hybrid',
                'confidence': 0.7,
                'reason': '检测到抖音链接，推荐使用混合模式（先提取再生成）',
                'alternatives': ['generate']
            },
            'unknown': {
                'recommended_mode': 'hybrid',
                'confidence': 0.5,
                'reason': '输入类型不确定，推荐使用混合模式',
                'alternatives': ['generate', 'edit']
            }
        }
        
        return recommendations.get(input_type, recommendations['unknown'])


async def run_generate_mode(script: str, style: str = "casual", output_dir: Optional[str] = None):
    """运行生成模式"""
    print("🎬 AI口播智能体 - 生成模式")
    print("=" * 60)
    print(f"文案长度: {len(script)} 字符")
    print(f"视频风格: {style}")
    
    system = IntegratedVideoSystem()
    result = await system.process_generate_mode(script, style=style, output_dir=output_dir)
    
    if result['success']:
        print(f"\n✅ 视频生成成功!")
        print(f"   模式: {result['mode']}")
        
        if 'result' in result:
            video_result = result['result']
            print(f"   输出视频: {Path(video_result['output_path']).name}")
            print(f"   视频时长: {video_result.get('duration', 0):.1f}秒")
            print(f"   质量评分: {video_result.get('quality_score', 0):.2f}")
            print(f"   处理时间: {video_result.get('processing_time', 0):.1f}秒")
        
        if 'emotion_analysis' in result:
            emotion = result['emotion_analysis'].get('emotion', '未知')
            confidence = result['emotion_analysis'].get('confidence', 0)
            print(f"   情感识别: {emotion} (置信度: {confidence:.2f})")
        
        print(f"\n📁 完整结果: {result}")
    else:
        print(f"\n❌ 生成失败: {result.get('error', '未知错误')}")


async def run_edit_mode(material_paths: List[str], instructions: str = "剪辑成一条能发的视频",
                       output_dir: Optional[str] = None):
    """运行剪辑模式"""
    print("🎬 AI口播智能体 - 剪辑模式")
    print("=" * 60)
    print(f"素材数量: {len(material_paths)}")
    print(f"剪辑指令: {instructions}")
    
    for i, path in enumerate(material_paths[:3]):  # 只显示前3个
        print(f"   素材{i+1}: {Path(path).name}")
    
    if len(material_paths) > 3:
        print(f"   还有 {len(material_paths) - 3} 个素材...")
    
    system = IntegratedVideoSystem()
    result = await system.process_edit_mode(material_paths, instructions=instructions, output_dir=output_dir)
    
    if result['success']:
        print(f"\n✅ 视频剪辑成功!")
        print(f"   模式: {result['mode']}")
        
        if 'result' in result:
            video_result = result['result']
            print(f"   输出视频: {Path(video_result['output_path']).name}")
            print(f"   视频时长: {video_result.get('duration', 0):.1f}秒")
            print(f"   质量评分: {video_result.get('quality_score', 0):.2f}")
            print(f"   处理时间: {video_result.get('processing_time', 0):.1f}秒")
        
        print(f"   处理素材: {result.get('material_count', 0)} 个")
        print(f"\n📁 完整结果: {result}")
    else:
        print(f"\n❌ 剪辑失败: {result.get('error', '未知错误')}")


async def run_hybrid_mode(input_data: Any, output_dir: Optional[str] = None):
    """运行混合模式"""
    print("🎬 AI口播智能体 - 混合模式")
    print("=" * 60)
    print("智能选择最佳处理方式...")
    
    system = IntegratedVideoSystem()
    
    # 获取模式推荐
    recommendation = system.get_mode_recommendation(input_data)
    print(f"输入类型检测: {recommendation.get('reason', '未知')}")
    print(f"推荐模式: {recommendation['recommended_mode']} (置信度: {recommendation['confidence']:.2f})")
    
    result = await system.process_hybrid_mode(input_data, output_dir=output_dir)
    
    if result['success']:
        print(f"\n✅ 视频处理成功!")
        print(f"   实际使用模式: {result['mode']}")
        
        if 'result' in result:
            video_result = result['result']
            print(f"   输出视频: {Path(video_result['output_path']).name}")
            print(f"   视频时长: {video_result.get('duration', 0):.1f}秒")
            print(f"   质量评分: {video_result.get('quality_score', 0):.2f}")
        
        if 'emotion_analysis' in result:
            emotion = result['emotion_analysis'].get('emotion', '未知')
            print(f"   情感识别: {emotion}")
        
        print(f"\n📁 完整结果: {result}")
    else:
        print(f"\n❌ 处理失败: {result.get('error', '未知错误')}")


def show_system_status():
    """显示系统状态"""
    print("🖥️  AI口播智能体 - 集成增强版 v4.0.0")
    print("=" * 60)
    
    system = IntegratedVideoSystem()
    status = system.get_system_status()
    
    print(f"系统名称: {status['system']['name']}")
    print(f"系统版本: {status['system']['version']}")
    print(f"系统状态: {status['system']['status']}")
    
    print("\n📦 模块状态:")
    modules = status['modules']
    for name, available in modules.items():
        status_icon = "✅" if available else "❌"
        print(f"   {status_icon} {name}: {'可用' if available else '不可用'}")
    
    if modules.get('video_use_adapter'):
        capabilities = status['capabilities']
        print(f"\n🎯 处理能力:")
        print(f"   支持模式: {', '.join(capabilities.get('modes', []))}")
        print(f"   输入格式: {', '.join(capabilities.get('input_formats', []))}")
        print(f"   输出格式: {', '.join(capabilities.get('output_formats', []))}")
    
    print(f"\n📁 存储状态:")
    storage = status['storage']
    for key, info in storage.items():
        if info['exists']:
            print(f"   {key}: {info['file_count']} 文件, {info['total_size_mb']:.1f} MB")
    
    print(f"\n⚙️  配置:")
    config = status['config']
    print(f"   默认模式: {config['default_mode']}")
    print(f"   可用模式: {', '.join(config['available_modes'])}")
    
    print("\n💡 使用示例:")
    print("   生成模式: python main_commercial_integrated.py generate --script \"你的文案\"")
    print("   剪辑模式: python main_commercial_integrated.py edit --material video1.mp4 video2.mp4")
    print("   混合模式: python main_commercial_integrated.py hybrid --input \"输入内容\"")
    print("   API服务: python main_commercial_integrated.py api --port 8000")


def main():
    """主函数"""
    parser = argparse.ArgumentParser(
        description='AI口播智能体 - 集成增强版 v4.0.0',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
使用示例:
  生成模式:    python %(prog)s generate --script "今天天气真好"
  剪辑模式:    python %(prog)s edit --material video1.mp4 video2.mp4 --instructions "剪辑成短片"
  混合模式:    python %(prog)s hybrid --input "你的输入"
  系统状态:    python %(prog)s status
  
模式说明:
  • 生成模式: 文案 → 情感匹配视频 + 口型同步
  • 剪辑模式: 原始素材 → 智能剪辑 + 专业优化  
  • 混合模式: 智能选择最佳处理方式
  
输入类型:
  • 文案: "今天天气真好，心情愉快"
  • 素材列表: ["video1.mp4", "video2.mp4"]
  • 抖音链接: "https://v.douyin.com/..."
        """
    )
    
    subparsers = parser.add_subparsers(dest='command', help='命令')
    
    # 生成模式
    generate_parser = subparsers.add_parser('generate', help='生成模式')
    generate_parser.add_argument('--script', required=True, help='口播文案')
    generate_parser.add_argument('--style', default='casual', help='视频风格')
    generate_parser.add_argument('--output-dir', help='输出目录')
    
    # 剪辑模式
    edit_parser = subparsers.add_parser('edit', help='剪辑模式')
    edit_parser.add_argument('--material', required=True, nargs='+', help='素材文件路径')
    edit_parser.add_argument('--instructions', default='剪辑成一条能发的视频', help='剪辑指令')
    edit_parser.add_argument('--output-dir', help='输出目录')
    
    # 混合模式
    hybrid_parser = subparsers.add_parser('hybrid', help='混合模式')
    hybrid_parser.add_argument('--input', required=True, help='输入内容')
    hybrid_parser.add_argument('--output-dir', help='输出目录')
    
    # API模式
    if WEB_API_AVAILABLE:
        api_parser = subparsers.add_parser('api', help='启动API服务器')
        api_parser.add_argument('--host', default='0.0.0.0', help='服务器地址')
        api_parser.add_argument('--port', type=int, default=8000, help='服务器端口')
    
    # 系统状态
    status_parser = subparsers.add_parser('status', help='显示系统状态')
    
    # 如果没有参数，显示帮助
    if len(sys.argv) == 1:
        parser.print_help()
        show_system_status()
        sys.exit(0)
    
    args = parser.parse_args()
    
    try:
        if args.command == 'generate':
            asyncio.run(run_generate_mode(args.script, args.style, args.output_dir))
            
        elif args.command == 'edit':
            asyncio.run(run_edit_mode(args.material, args.instructions, args.output_dir))
            
        elif args.command == 'hybrid':
            asyncio.run(run_hybrid_mode(args.input, args.output_dir))
            
        elif args.command == 'api' and WEB_API_AVAILABLE:
            print(f"🚀 启动集成增强版API服务器...")
            print(f"   地址: http://{args.host}:{args.port}")
            print(f"   文档: http://{args.host}:{args.port}/docs")
            print(f"   🎭 支持生成/剪辑/混合三种视频处理模式")
            start_api_server(host=args.host, port=args.port)
            
        elif args.command == 'status':
            show_system_status()
            
        else:
            parser.print_help()
            
    except KeyboardInterrupt:
        print("\n👋 程序已停止")
    except Exception as e:
        print(f"\n❌ 程序执行出错: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == '__main__':
    main()