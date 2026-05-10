"""
HyperFrames 渲染引擎 - 核心集成模块

实现 HTML → 视频渲染，支持三种模式：
1. 模板模式：HTML模板 + 数据 → 视频
2. 数据可视化模式：图表数据 → 动画视频
3. 动态生成模式：AI生成 HTML → 视频
"""

import os
import sys
import json
import subprocess
import tempfile
import shutil
from pathlib import Path
from typing import Dict, List, Optional, Any, Union
import logging
from datetime import datetime

logger = logging.getLogger(__name__)


class HyperFramesRenderEngine:
    """HyperFrames 渲染引擎主类"""
    
    def __init__(self, hyperframes_path: Optional[str] = None):
        """
        初始化渲染引擎
        
        Args:
            hyperframes_path: HyperFrames 项目路径，默认为 /workspace/hyperframes-integration
        """
        self.hyperframes_path = Path(hyperframes_path) if hyperframes_path else Path("/workspace/hyperframes-integration")
        self.project_root = Path("/workspace/koubo-ai")
        
        # 检查 HyperFrames 是否存在
        if not self.hyperframes_path.exists():
            raise FileNotFoundError(f"HyperFrames 项目不存在: {self.hyperframes_path}")
        
        # 创建必要的目录
        self._create_directories()
        
        # 检查 Node.js 环境
        self._check_environment()
        
        # 初始化配置
        self.config = self._load_config()
        
        logger.info(f"✅ HyperFrames 渲染引擎初始化完成")
        logger.info(f"   HyperFrames 路径: {self.hyperframes_path}")
        logger.info(f"   节点版本: {self._get_node_version()}")
    
    def _create_directories(self):
        """创建必要的目录结构"""
        directories = [
            self.project_root / "templates" / "hyperframes",
            self.project_root / "data" / "hyperframes",
            self.project_root / "outputs" / "hyperframes",
            self.project_root / "temp" / "hyperframes",
            self.project_root / "logs" / "hyperframes"
        ]
        
        for directory in directories:
            directory.mkdir(parents=True, exist_ok=True)
            logger.debug(f"目录已创建: {directory}")
    
    def _check_environment(self):
        """检查环境依赖"""
        dependencies = ['node', 'npm', 'ffmpeg']
        
        for dep in dependencies:
            try:
                result = subprocess.run([dep, '--version'], 
                                      capture_output=True, 
                                      text=True)
                if result.returncode == 0:
                    logger.info(f"✅ 依赖检查: {dep} 可用")
                else:
                    logger.warning(f"⚠️  依赖检查: {dep} 不可用")
            except Exception as e:
                logger.error(f"❌ 依赖检查失败: {dep} - {e}")
                raise RuntimeError(f"缺少必要依赖: {dep}")
    
    def _load_config(self) -> Dict[str, Any]:
        """加载配置"""
        config_file = self.project_root / "config" / "hyperframes" / "config.yaml"
        
        default_config = {
            'rendering': {
                'quality': 'high',
                'fps': 30,
                'resolution': '1920x1080',
                'codec': 'libx264',
                'audio_codec': 'aac'
            },
            'templates': {
                'default_template': 'basic',
                'enable_cache': True,
                'cache_ttl': 3600
            },
            'performance': {
                'max_concurrent': 2,
                'timeout': 300,
                'retry_count': 3
            },
            'paths': {
                'templates': 'templates/hyperframes',
                'outputs': 'outputs/hyperframes',
                'temp': 'temp/hyperframes'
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
                logger.warning(f"配置文件加载失败，使用默认配置: {e}")
        
        return default_config
    
    def _deep_merge(self, base: Dict, update: Dict):
        """深度合并字典"""
        for key, value in update.items():
            if key in base and isinstance(base[key], dict) and isinstance(value, dict):
                self._deep_merge(base[key], value)
            else:
                base[key] = value
    
    def _get_node_version(self) -> str:
        """获取 Node.js 版本"""
        try:
            result = subprocess.run(['node', '--version'], 
                                  capture_output=True, 
                                  text=True)
            return result.stdout.strip()
        except:
            return "未知"
    
    def render_template(self, template_name: str, data: Dict[str, Any], 
                       output_name: Optional[str] = None) -> Dict[str, Any]:
        """
        渲染 HTML 模板为视频
        
        Args:
            template_name: 模板名称或 HTML 内容
            data: 模板数据
            output_name: 输出文件名，默认为时间戳
        
        Returns:
            渲染结果字典
        """
        start_time = datetime.now()
        
        try:
            # 创建临时工作目录
            with tempfile.TemporaryDirectory(prefix='hyperframes_') as temp_dir:
                temp_path = Path(temp_dir)
                
                # 确定模板类型
                if template_name.endswith('.html') or '<html' in template_name:
                    # 直接提供 HTML 内容
                    html_content = template_name
                    template_path = temp_path / "template.html"
                    template_path.write_text(html_content, encoding='utf-8')
                else:
                    # 加载模板文件
                    template_path = self._load_template_file(template_name, temp_path)
                
                # 处理数据绑定
                processed_html = self._process_data_binding(template_path, data)
                
                # 保存处理后的 HTML
                final_html_path = temp_path / "final.html"
                final_html_path.write_text(processed_html, encoding='utf-8')
                
                # 生成输出文件名
                if not output_name:
                    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                    output_name = f"video_{timestamp}.mp4"
                
                output_path = self.project_root / "outputs" / "hyperframes" / output_name
                
                # 调用 HyperFrames 渲染
                render_result = self._call_hyperframes_render(final_html_path, output_path)
                
                # 计算处理时间
                processing_time = (datetime.now() - start_time).total_seconds()
                
                result = {
                    'success': True,
                    'output_path': str(output_path),
                    'template_name': template_name,
                    'processing_time': processing_time,
                    'file_size': output_path.stat().st_size if output_path.exists() else 0,
                    'metadata': {
                        'rendered_at': datetime.now().isoformat(),
                        'data_keys': list(data.keys()),
                        'template_type': 'html_template'
                    }
                }
                
                logger.info(f"✅ 模板渲染成功: {output_path.name}")
                logger.info(f"   处理时间: {processing_time:.1f}秒")
                
                return result
                
        except Exception as e:
            logger.error(f"❌ 模板渲染失败: {e}", exc_info=True)
            return {
                'success': False,
                'error': str(e),
                'processing_time': (datetime.now() - start_time).total_seconds()
            }
    
    def _load_template_file(self, template_name: str, temp_path: Path) -> Path:
        """加载模板文件"""
        # 检查模板目录
        template_dir = self.project_root / "templates" / "hyperframes"
        
        # 尝试多种可能的模板路径
        possible_paths = [
            template_dir / f"{template_name}.html",
            template_dir / template_name,
            template_dir / "default" / f"{template_name}.html",
            Path("/workspace/hyperframes-integration/registry") / f"{template_name}.html"
        ]
        
        for template_path in possible_paths:
            if template_path.exists():
                logger.info(f"找到模板: {template_path}")
                
                # 复制到临时目录
                temp_template = temp_path / "template.html"
                shutil.copy2(template_path, temp_template)
                return temp_template
        
        # 如果找不到，使用默认模板
        logger.warning(f"未找到模板: {template_name}，使用默认模板")
        return self._create_default_template(temp_path)
    
    def _create_default_template(self, temp_path: Path) -> Path:
        """创建默认模板"""
        default_template = """
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>HyperFrames 视频模板</title>
    <style>
        body {
            margin: 0;
            padding: 0;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            font-family: 'Microsoft YaHei', sans-serif;
            color: white;
            height: 1080px;
            width: 1920px;
            overflow: hidden;
        }
        .container {
            display: flex;
            flex-direction: column;
            justify-content: center;
            align-items: center;
            height: 100%;
            text-align: center;
        }
        h1 {
            font-size: 72px;
            margin-bottom: 30px;
            text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
        }
        p {
            font-size: 36px;
            max-width: 80%;
            line-height: 1.5;
            opacity: 0;
            animation: fadeIn 2s forwards;
            animation-delay: 1s;
        }
        @keyframes fadeIn {
            from { opacity: 0; transform: translateY(20px); }
            to { opacity: 1; transform: translateY(0); }
        }
    </style>
</head>
<body>
    <div class="container">
        <h1 data-duration="3">{{ title }}</h1>
        <p data-start="1" data-duration="5">{{ content }}</p>
    </div>
</body>
</html>
        """
        
        template_path = temp_path / "template.html"
        template_path.write_text(default_template, encoding='utf-8')
        return template_path
    
    def _process_data_binding(self, template_path: Path, data: Dict[str, Any]) -> str:
        """处理数据绑定"""
        html_content = template_path.read_text(encoding='utf-8')
        
        # 简单的模板变量替换
        for key, value in data.items():
            placeholder = f"{{{{ {key} }}}}"
            if placeholder in html_content:
                html_content = html_content.replace(placeholder, str(value))
        
        # 处理特殊的数据结构
        if 'items' in data and isinstance(data['items'], list):
            # 生成列表项
            items_html = ""
            for i, item in enumerate(data['items']):
                items_html += f'<li data-start="{i*0.5}" data-duration="2">{item}</li>\n'
            
            if '{{ items }}' in html_content:
                html_content = html_content.replace('{{ items }}', items_html)
        
        return html_content
    
    def _call_hyperframes_render(self, html_path: Path, output_path: Path) -> bool:
        """调用 HyperFrames 渲染"""
        try:
            # 构建渲染命令
            cmd = [
                'node',
                str(self.hyperframes_path / 'packages' / 'cli' / 'dist' / 'cli.js'),
                'render',
                str(html_path),
                '-o', str(output_path),
                '--fps', str(self.config['rendering']['fps']),
                '--width', '1920',
                '--height', '1080'
            ]
            
            logger.info(f"执行渲染命令: {' '.join(cmd)}")
            
            # 执行渲染
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
            
            if result.returncode == 0:
                logger.info(f"✅ HyperFrames 渲染成功")
                if result.stdout:
                    logger.debug(f"渲染输出: {result.stdout[:500]}")
                return True
            else:
                logger.error(f"❌ HyperFrames 渲染失败: {result.stderr}")
                return False
                
        except subprocess.TimeoutExpired:
            logger.error("❌ HyperFrames 渲染超时")
            return False
        except Exception as e:
            logger.error(f"❌ HyperFrames 渲染异常: {e}")
            return False
    
    def render_data_visualization(self, chart_data: Dict[str, Any], 
                                 chart_type: str = 'bar',
                                 output_name: Optional[str] = None) -> Dict[str, Any]:
        """
        渲染数据可视化视频
        
        Args:
            chart_data: 图表数据
            chart_type: 图表类型 (bar, line, pie, scatter)
            output_name: 输出文件名
        
        Returns:
            渲染结果字典
        """
        start_time = datetime.now()
        
        try:
            # 生成图表 HTML
            chart_html = self._generate_chart_html(chart_data, chart_type)
            
            # 使用模板渲染
            return self.render_template(chart_html, chart_data, output_name)
            
        except Exception as e:
            logger.error(f"❌ 数据可视化渲染失败: {e}", exc_info=True)
            return {
                'success': False,
                'error': str(e),
                'processing_time': (datetime.now() - start_time).total_seconds()
            }
    
    def _generate_chart_html(self, chart_data: Dict[str, Any], chart_type: str) -> str:
        """生成图表 HTML"""
        # 这里可以使用 Chart.js、D3.js 等库生成图表
        # 简化实现：生成基本的图表 HTML
        
        title = chart_data.get('title', '数据可视化图表')
        labels = chart_data.get('labels', [])
        values = chart_data.get('values', [])
        
        chart_html = f"""
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>数据可视化 - {title}</title>
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <style>
        body {{
            margin: 0;
            padding: 50px;
            background: #f5f5f5;
            font-family: 'Microsoft YaHei', sans-serif;
            height: 1080px;
            width: 1920px;
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
        }}
        .chart-container {{
            width: 1600px;
            height: 800px;
            background: white;
            border-radius: 20px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.1);
            padding: 40px;
        }}
        h1 {{
            color: #333;
            font-size: 48px;
            margin-bottom: 30px;
            text-align: center;
        }}
    </style>
</head>
<body>
    <div class="chart-container">
        <h1 data-duration="2">{title}</h1>
        <canvas id="myChart" width="1600" height="600"></canvas>
    </div>
    
    <script>
        const ctx = document.getElementById('myChart').getContext('2d');
        
        // 动画效果
        let animationDelay = 0;
        
        const chart = new Chart(ctx, {{
            type: '{chart_type}',
            data: {{
                labels: {json.dumps(labels)},
                datasets: [{{
                    label: '数据',
                    data: {json.dumps(values)},
                    backgroundColor: {json.dumps(self._generate_colors(len(values)))},
                    borderColor: 'rgba(54, 162, 235, 1)',
                    borderWidth: 2
                }}]
            }},
            options: {{
                responsive: false,
                animation: {{
                    duration: 2000,
                    delay: (context) => {{
                        animationDelay += 100;
                        return animationDelay;
                    }}
                }},
                plugins: {{
                    legend: {{
                        labels: {{
                            font: {{
                                size: 24
                            }}
                        }}
                    }}
                }},
                scales: {{
                    y: {{
                        beginAtZero: true,
                        ticks: {{
                            font: {{
                                size: 20
                            }}
                        }}
                    }},
                    x: {{
                        ticks: {{
                            font: {{
                                size: 20
                            }}
                        }}
                    }}
                }}
            }}
        }});
        
        // 自动播放动画
        setTimeout(() => {{
            chart.update();
        }}, 500);
    </script>
</body>
</html>
        """
        
        return chart_html
    
    def _generate_colors(self, count: int) -> List[str]:
        """生成颜色数组"""
        import colorsys
        colors = []
        for i in range(count):
            hue = i / count
            rgb = colorsys.hsv_to_rgb(hue, 0.7, 0.9)
            colors.append(f'rgba({int(rgb[0]*255)}, {int(rgb[1]*255)}, {int(rgb[2]*255)}, 0.7)')
        return colors
    
    def batch_render(self, tasks: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        批量渲染
        
        Args:
            tasks: 渲染任务列表
        
        Returns:
            渲染结果列表
        """
        results = []
        
        for i, task in enumerate(tasks):
            logger.info(f"处理任务 {i+1}/{len(tasks)}")
            
            try:
                task_type = task.get('type', 'template')
                
                if task_type == 'template':
                    result = self.render_template(
                        template_name=task['template'],
                        data=task.get('data', {}),
                        output_name=task.get('output_name')
                    )
                elif task_type == 'data_visualization':
                    result = self.render_data_visualization(
                        chart_data=task['data'],
                        chart_type=task.get('chart_type', 'bar'),
                        output_name=task.get('output_name')
                    )
                else:
                    result = {
                        'success': False,
                        'error': f'未知的任务类型: {task_type}'
                    }
                
                results.append(result)
                
            except Exception as e:
                logger.error(f"任务 {i+1} 处理失败: {e}")
                results.append({
                    'success': False,
                    'error': str(e)
                })
        
        return results
    
    def get_system_status(self) -> Dict[str, Any]:
        """获取系统状态"""
        return {
            'engine': {
                'version': '5.0.0',
                'status': 'running',
                'hyperframes_path': str(self.hyperframes_path),
                'node_version': self._get_node_version()
            },
            'config': self.config,
            'paths': {
                'templates': str(self.project_root / "templates" / "hyperframes"),
                'outputs': str(self.project_root / "outputs" / "hyperframes"),
                'temp': str(self.project_root / "temp" / "hyperframes")
            },
            'capabilities': [
                'template_rendering',
                'data_visualization',
                'batch_processing',
                'html_to_video'
            ]
        }


def create_hyperframes_engine() -> HyperFramesRenderEngine:
    """创建 HyperFrames 渲染引擎"""
    return HyperFramesRenderEngine()


def test_hyperframes_engine():
    """测试 HyperFrames 引擎"""
    print("🧪 测试 HyperFrames 渲染引擎")
    
    try:
        engine = HyperFramesRenderEngine()
        
        # 测试系统状态
        status = engine.get_system_status()
        print(f"✅ 引擎状态: {status['engine']['status']}")
        print(f"   Node版本: {status['engine']['node_version']}")
        
        # 测试模板渲染
        print("\n📝 测试模板渲染...")
        test_data = {
            'title': '测试视频标题',
            'content': '这是一个通过 HyperFrames 渲染的测试视频内容。'
        }
        
        result = engine.render_template('default', test_data, 'test_video.mp4')
        
        if result['success']:
            print(f"✅ 模板渲染测试成功!")
            print(f"   输出文件: {result['output_path']}")
            print(f"   处理时间: {result['processing_time']:.1f}秒")
        else:
            print(f"❌ 模板渲染测试失败: {result.get('error')}")
        
        # 测试数据可视化
        print("\n📊 测试数据可视化...")
        chart_data = {
            'title': '销售数据可视化',
            'labels': ['一月', '二月', '三月', '四月', '五月'],
            'values': [120, 150, 180, 210, 190]
        }
        
        viz_result = engine.render_data_visualization(chart_data, 'bar', 'chart_video.mp4')
        
        if viz_result['success']:
            print(f"✅ 数据可视化测试成功!")
            print(f"   输出文件: {viz_result['output_path']}")
        else:
            print(f"❌ 数据可视化测试失败: {viz_result.get('error')}")
        
        print("\n🎉 HyperFrames 引擎测试完成!")
        
    except Exception as e:
        print(f"❌ 引擎测试失败: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    # 配置日志
    logging.basicConfig(level=logging.INFO)
    
    test_hyperframes_engine()