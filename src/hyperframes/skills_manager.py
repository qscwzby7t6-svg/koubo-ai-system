"""
HyperFrames Skills Manager - 智能技能管理器

集成 HyperFrames 完整的 AI Agent Skills 系统，实现：
1. 模板技能: HTML视频合成、动画、字幕、音频响应
2. CLI技能: 开发循环命令
3. 媒体技能: TTS、转录、背景移除
4. 注册技能: 50+预置块和组件
5. 可视化技能: 图表、动画、转场效果
"""

import os
import sys
import json
import yaml
from pathlib import Path
from typing import Dict, List, Optional, Any, Callable
from dataclasses import dataclass, asdict
from enum import Enum
import logging

logger = logging.getLogger(__name__)


class SkillType(Enum):
    """技能类型"""
    TEMPLATE = "template"
    CLI = "cli"
    MEDIA = "media"
    REGISTRY = "registry"
    VISUALIZATION = "visualization"
    ANIMATION = "animation"


@dataclass
class SkillDefinition:
    """技能定义"""
    name: str
    skill_type: SkillType
    description: str
    commands: List[str]
    capabilities: List[str]
    requirements: Dict[str, Any]
    output_format: str
    parameters: Dict[str, str]
    
    def to_dict(self) -> Dict:
        """转换为字典"""
        result = asdict(self)
        result['skill_type'] = self.skill_type.value
        return result


class HyperFramesSkillsManager:
    """HyperFrames 技能管理器"""
    
    def __init__(self):
        self.skills_base = Path("/workspace/hyperframes-integration/skills")
        self.project_root = Path("/workspace/koubo-ai")
        
        # 创建技能目录结构
        self._create_skill_structure()
        
        # 加载技能配置
        self.skills = self._load_skills()
        
        # 技能注册表
        self.registered_skills: Dict[str, Callable] = {}
        
        logger.info(f"✅ HyperFrames Skills Manager 初始化完成")
        logger.info(f"   已加载 {len(self.skills)} 个技能")
    
    def _create_skill_structure(self):
        """创建技能目录结构"""
        directories = [
            self.project_root / "skills",
            self.project_root / "skills" / "hyperframes",
            self.project_root / "skills" / "hyperframes" / "assets",
            self.project_root / "skills" / "hyperframes" / "templates",
            self.project_root / "skills" / "hyperframes" / "configs",
            self.project_root / "skills" / "registry",
            self.project_root / "logs" / "skills"
        ]
        
        for directory in directories:
            directory.mkdir(parents=True, exist_ok=True)
    
    def _load_skills(self) -> Dict[str, SkillDefinition]:
        """从HyperFrames项目加载技能"""
        skills = {}
        
        # 核心技能目录
        skill_dirs = [
            "hyperframes",
            "hyperframes-cli",
            "hyperframes-media",
            "hyperframes-registry",
            "gsap",
            "animejs",
            "css-animations",
            "lottie",
            "three",
            "waapi",
            "tailwind",
            "website-to-hyperframes",
            "remotion-to-hyperframes"
        ]
        
        for skill_dir in skill_dirs:
            skill_path = self.skills_base / skill_dir
            if skill_path.exists():
                skill = self._load_skill_definition(skill_dir, skill_path)
                if skill:
                    skills[skill.name] = skill
                    logger.info(f"   ✅ 技能加载: {skill.name}")
        
        return skills
    
    def _load_skill_definition(self, skill_dir: str, skill_path: Path) -> Optional[SkillDefinition]:
        """加载技能定义"""
        try:
            # 检查 SKILL.md 文件
            skill_md = skill_path / "SKILL.md"
            skill_json = skill_path / "skill.json"
            
            if skill_md.exists():
                # 从 Markdown 文件解析
                content = skill_md.read_text(encoding='utf-8')
                return self._parse_skill_from_markdown(skill_dir, content)
            elif skill_json.exists():
                # 从 JSON 文件加载
                content = skill_json.read_text(encoding='utf-8')
                return self._parse_skill_from_json(skill_dir, content)
            else:
                return None
                
        except Exception as e:
            logger.error(f"技能定义加载失败 {skill_dir}: {e}")
            return None
    
    def _parse_skill_from_markdown(self, skill_dir: str, content: str) -> SkillDefinition:
        """从Markdown解析技能定义"""
        # 解析 YAML Front Matter
        lines = content.split('\n')
        
        name = skill_dir
        description = ""
        commands = []
        capabilities = []
        
        # 跳过 Front Matter 和标题
        i = 0
        in_description = False
        
        for line in lines:
            if line.strip() == '---' and i == 0:
                i += 1
                continue
            elif line.strip() == '---':
                break
            elif i == 1 and ':' in line:
                key, value = line.split(':', 1)
                key = key.strip()
                value = value.strip()
                
                if key == 'name':
                    name = value
                elif key == 'description':
                    description = value
            elif '## Approach' in line:
                in_description = True
            elif in_description:
                if description:
                    description += " " + line.strip()
        
        # 根据技能类型设置默认参数
        skill_type = self._detect_skill_type(skill_dir)
        
        if skill_type == SkillType.TEMPLATE:
            capabilities = [
                "HTML视频合成",
                "动画创建",
                "字幕同步",
                "音频响应式动画",
                "场景转场"
            ]
            commands = ["/hyperframes", "/hf"]
            
        elif skill_type == SkillType.CLI:
            capabilities = [
                "开发循环命令",
                "初始化项目",
                "代码检查",
                "预览渲染",
                "视频生成"
            ]
            commands = ["/hyperframes-cli", "/hfc"]
            
        elif skill_type == SkillType.MEDIA:
            capabilities = [
                "TTS语音合成",
                "音频转录",
                "背景移除",
                "媒体预处理",
                "资源优化"
            ]
            commands = ["/hyperframes-media", "/hfm"]
            
        elif skill_type == SkillType.REGISTRY:
            capabilities = [
                "块和组件管理",
                "模板安装",
                "更新检测",
                "依赖管理"
            ]
            commands = ["/hyperframes-registry", "/hfr"]
            
        elif skill_type == SkillType.VISUALIZATION:
            capabilities = [
                "图表动画",
                "数据可视化",
                "动态图形",
                "统计图创建"
            ]
            commands = [f"/{skill_dir}"]
            
        else:
            capabilities = ["动画制作"]
            commands = [f"/{skill_dir}"]
        
        # 创建技能定义
        return SkillDefinition(
            name=name,
            skill_type=skill_type,
            description=description or f"HyperFrames {skill_dir} 技能",
            commands=commands,
            capabilities=capabilities,
            requirements={"node": ">=22"},
            output_format="html",
            parameters={}
        )
    
    def _parse_skill_from_json(self, skill_dir: str, content: str) -> SkillDefinition:
        """从JSON解析技能定义"""
        try:
            data = json.loads(content)
            
            return SkillDefinition(
                name=data.get('name', skill_dir),
                skill_type=SkillType(data.get('skill_type', 'template')),
                description=data.get('description', ''),
                commands=data.get('commands', []),
                capabilities=data.get('capabilities', []),
                requirements=data.get('requirements', {}),
                output_format=data.get('output_format', 'html'),
                parameters=data.get('parameters', {})
            )
        except Exception as e:
            logger.error(f"JSON解析失败: {e}")
            return SkillDefinition(
                name=skill_dir,
                skill_type=self._detect_skill_type(skill_dir),
                description=f"HyperFrames {skill_dir} 技能",
                commands=[],
                capabilities=[],
                requirements={},
                output_format="html",
                parameters={}
            )
    
    def _detect_skill_type(self, skill_dir: str) -> SkillType:
        """检测技能类型"""
        skill_type_map = {
            'hyperframes': SkillType.TEMPLATE,
            'hyperframes-cli': SkillType.CLI,
            'hyperframes-media': SkillType.MEDIA,
            'hyperframes-registry': SkillType.REGISTRY,
            'gsap': SkillType.ANIMATION,
            'animejs': SkillType.ANIMATION,
            'css-animations': SkillType.ANIMATION,
            'lottie': SkillType.ANIMATION,
            'three': SkillType.ANIMATION,
            'waapi': SkillType.ANIMATION,
            'tailwind': SkillType.VISUALIZATION,
            'website-to-hyperframes': SkillType.TEMPLATE,
            'remotion-to-hyperframes': SkillType.TEMPLATE
        }
        
        return skill_type_map.get(skill_dir, SkillType.TEMPLATE)
    
    def register_skill(self, name: str, func: Callable, description: str = ""):
        """注册自定义技能"""
        self.registered_skills[name] = func
        
        # 创建技能定义
        if name not in self.skills:
            skill_def = SkillDefinition(
                name=name,
                skill_type=SkillType.TEMPLATE,
                description=description or f"自定义技能: {name}",
                commands=[f"/{name}"],
                capabilities=["自定义视频处理"],
                requirements={},
                output_format="mp4",
                parameters={}
            )
            self.skills[name] = skill_def
        
        logger.info(f"✅ 技能注册: {name}")
    
    def execute_skill(self, skill_name: str, **kwargs) -> Dict[str, Any]:
        """执行技能"""
        try:
            # 检查技能是否可用
            if skill_name in self.registered_skills:
                # 执行注册的技能
                result = self.registered_skills[skill_name](**kwargs)
                return {
                    'success': True,
                    'skill': skill_name,
                    'result': result,
                    'executor': 'python'
                }
            elif skill_name.startswith('hyperframes'):
                # 执行HyperFrames技能
                return self._execute_hyperframes_skill(skill_name, **kwargs)
            else:
                return {
                    'success': False,
                    'error': f'未知的技能: {skill_name}',
                    'available_skills': list(self.skills.keys())
                }
                
        except Exception as e:
            logger.error(f"技能执行失败 {skill_name}: {e}")
            return {
                'success': False,
                'error': str(e),
                'skill': skill_name
            }
    
    def _execute_hyperframes_skill(self, skill_name: str, **kwargs) -> Dict[str, Any]:
        """执行HyperFrames技能"""
        # 这里根据技能类型执行不同的命令
        # 简化实现：调用对应的CLI命令
        
        import subprocess
        
        # 技能映射到CLI命令
        skill_commands = {
            'hyperframes': ['node', 'packages/cli/dist/cli.js', 'render'],
            'hyperframes-cli': ['node', 'packages/cli/dist/cli.js', 'init'],
            'hyperframes-media': ['node', 'packages/cli/dist/cli.js', 'process-media']
        }
        
        if skill_name not in skill_commands:
            return {
                'success': False,
                'error': f'暂不支持执行: {skill_name}',
                'skills': list(skill_commands.keys())
            }
        
        try:
            # 构建命令
            cmd = skill_commands[skill_name]
            
            # 添加参数
            if 'html_path' in kwargs:
                cmd.append(str(kwargs['html_path']))
            if 'output_path' in kwargs:
                cmd.extend(['-o', str(kwargs['output_path'])])
            
            # 执行命令
            result = subprocess.run(
                cmd,
                cwd="/workspace/hyperframes-integration",
                capture_output=True,
                text=True,
                timeout=300
            )
            
            if result.returncode == 0:
                return {
                    'success': True,
                    'skill': skill_name,
                    'output': result.stdout,
                    'executor': 'hyperframes-cli'
                }
            else:
                return {
                    'success': False,
                    'error': result.stderr,
                    'skill': skill_name,
                    'executor': 'hyperframes-cli'
                }
                
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'skill': skill_name
            }
    
    def list_skills(self, filter_type: Optional[SkillType] = None) -> List[Dict[str, Any]]:
        """列出可用技能"""
        if filter_type:
            skills = [skill for skill in self.skills.values() if skill.skill_type == filter_type]
        else:
            skills = list(self.skills.values())
        
        return [skill.to_dict() for skill in skills]
    
    def get_skill_help(self, skill_name: str) -> Dict[str, Any]:
        """获取技能帮助"""
        if skill_name not in self.skills:
            return {
                'skill': skill_name,
                'available': False,
                'message': f'技能未找到: {skill_name}'
            }
        
        skill = self.skills[skill_name]
        
        return {
            'skill': skill.name,
            'description': skill.description,
            'type': skill.skill_type.value,
            'commands': skill.commands,
            'capabilities': skill.capabilities,
            'requirements': skill.requirements,
            'parameters': skill.parameters,
            'usage': self._generate_skill_usage(skill)
        }
    
    def _generate_skill_usage(self, skill: SkillDefinition) -> str:
        """生成技能使用示例"""
        usage_examples = {
            SkillType.TEMPLATE: """
使用方法:
  /hyperframes render <template.html> -o <output.mp4>
  示例: /hyperframes render data_viz.html -o chart_video.mp4
  """,
            SkillType.CLI: """
使用方法:
  /hyperframes-cli init my-video-project
  /hyperframes-cli preview template.html
  /hyperframes-cli render final.html -o video.mp4
  """,
            SkillType.MEDIA: """
使用方法:
  /hyperframes-media tts <text> -o <audio.mp3>
  /hyperframes-media transcribe <video.mp4> -o <transcript.json>
  /hyperframes-media remove-background <image.png> -o <output.png>
  """,
            SkillType.REGISTRY: """
使用方法:
  /hyperframes-registry list
  /hyperframes-registry add <block-name>
  /hyperframes-registry update <block-name>
  """,
            SkillType.ANIMATION: """
使用方法:
  /<animation-name> create <animation-type>
  示例: /gsap create timeline -o animation.html
  示例: /lottie create character -o character_animation.html
  """,
            SkillType.VISUALIZATION: """
使用方法:
  /<viz-name> create <chart-type> data=values
  示例: /tailwind create bar-chart data=[120,150,180,210,190]
  示例: /three create 3d-chart data=[[1,2],[3,4],[5,6]]
  """
        }
        
        return usage_examples.get(skill.skill_type, "使用方法待定")
    
    def create_template(self, template_name: str, template_data: Dict[str, Any]) -> Path:
        """创建HTML模板"""
        templates_dir = self.project_root / "skills" / "hyperframes" / "templates"
        
        # 确保目录存在
        templates_dir.mkdir(parents=True, exist_ok=True)
        
        # 创建模板文件
        template_path = templates_dir / f"{template_name}.html"
        
        # 生成HTML模板
        html_content = self._generate_html_template(template_data)
        
        # 写入文件
        template_path.write_text(html_content, encoding='utf-8')
        
        logger.info(f"✅ 模板创建成功: {template_path}")
        return template_path
    
    def _generate_html_template(self, template_data: Dict[str, Any]) -> str:
        """生成HTML模板"""
        title = template_data.get('title', 'HyperFrames 视频模板')
        description = template_data.get('description', '')
        template_type = template_data.get('type', 'general')
        
        # 根据模板类型选择不同的样式
        styles = self._get_template_style(template_type)
        
        html_template = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{title}</title>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}
        
        body {{
            width: 1920px;
            height: 1080px;
            overflow: hidden;
            background-color: {styles['bg_color']};
            color: {styles['text_color']};
            font-family: 'Microsoft YaHei', sans-serif;
        }}
        
        .scene {{
            position: absolute;
            width: 100%;
            height: 100%;
            {styles['scene_style']}
        }}
        
        .container {{
            position: relative;
            width: 100%;
            height: 100%;
            display: flex;
            flex-direction: column;
            justify-content: center;
            align-items: center;
            text-align: center;
            padding: 60px;
        }}
        
        .title {{
            font-size: 84px;
            margin-bottom: 40px;
            text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
            line-height: 1.2;
        }}
        
        .subtitle {{
            font-size: 42px;
            margin-bottom: 30px;
            opacity: 0.9;
            line-height: 1.4;
        }}
        
        .content {{
            font-size: 32px;
            max-width: 1400px;
            line-height: 1.6;
            margin-bottom: 40px;
        }}
        
        .highlight {{
            color: {styles['highlight_color']};
            font-weight: bold;
        }}
        
        /* Animation keyframes */
        @keyframes fadeIn {{
            from {{ opacity: 0; transform: translateY(30px); }}
            to {{ opacity: 1; transform: translateY(0); }}
        }}
        
        .title[data-start="0"] {{
            animation: fadeIn 1.5s ease-out;
        }}
        
        .subtitle[data-start="1.5"] {{
            animation: fadeIn 1.2s ease-out;
        }}
        
        .content[data-start="2.7"] {{
            animation: fadeIn 1.8s ease-out;
        }}
    </style>
</head>
<body>
    <div class="scene">
        <div class="container">
            <h1 class="title" data-start="0" data-duration="1.5">
                {title}
            </h1>
            <div class="subtitle" data-start="1.5" data-duration="1.2">
                {description}
            </div>
            <div class="content" data-start="2.7" data-duration="2.5">
                <span class="highlight">HyperFrames</span> 视频渲染引擎 - 专为AI Agent设计
                <br>
                支持动态数据绑定和动画效果
            </div>
        </div>
    </div>
</body>
</html>"""
        
        return html_template
    
    def _get_template_style(self, template_type: str) -> Dict[str, str]:
        """获取模板样式"""
        styles = {
            'general': {
                'bg_color': 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
                'text_color': 'white',
                'highlight_color': '#FFD700',
                'scene_style': 'background: linear-gradient(135deg, #667eea 0%, #764ba2 100%)'
            },
            'corporate': {
                'bg_color': '#1a365d',
                'text_color': '#f7fafc',
                'highlight_color': '#4299e1',
                'scene_style': 'background: linear-gradient(135deg, #2d3748 0%, #1a365d 100%)'
            },
            'creative': {
                'bg_color': 'linear-gradient(135deg, #f093fb 0%, #f5576c 100%)',
                'text_color': '#2d3748',
                'highlight_color': '#2d3748',
                'scene_style': 'background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%)'
            },
            'data': {
                'bg_color': '#f7fafc',
                'text_color': '#2d3748',
                'highlight_color': '#3182ce',
                'scene_style': 'background: linear-gradient(135deg, #f7fafc 0%, #e2e8f0 100%)'
            }
        }
        
        return styles.get(template_type, styles['general'])
    
    def create_data_visualization(self, data: Dict[str, Any], chart_type: str = 'bar') -> Path:
        """创建数据可视化模板"""
        template_data = {
            'title': f'数据可视化 - {chart_type}',
            'description': f'使用 {chart_type} 展示数据分布',
            'type': 'data',
            'chart_type': chart_type,
            'data': data
        }
        
        return self.create_template(f'chart_{chart_type}', template_data)
    
    def create_marketing_video(self, brand_data: Dict[str, Any]) -> Path:
        """创建营销视频模板"""
        template_data = {
            'title': brand_data.get('title', '营销视频'),
            'description': brand_data.get('description', '品牌营销内容'),
            'type': 'corporate',
            'brand': brand_data
        }
        
        return self.create_template(f'marketing_{brand_data.get("name", "brand")}', template_data)


class SkillPromptBuilder:
    """技能提示构建器"""
    
    @staticmethod
    def build_skill_prompt(skill_name: str, context: Dict[str, Any] = None) -> str:
        """构建技能提示"""
        prompt_templates = {
            'hyperframes': """
作为HyperFrames技能助手，你将帮助我创建{context}的视频。

请按照以下步骤操作：
1. 分析我的需求：{needs}
2. 创建HTML模板：使用合适的data-*属性和CSS样式
3. 添加动画：使用GSAP或CSS动画
4. 优化布局：确保适配各种分辨率
5. 生成最终HTML文件

如果你需要我提供更多信息，请告诉我。
""",
            'hyperframes-cli': """
作为HyperFrames CLI技能助手，你将帮助我设置和管理HyperFrames项目。

请执行以下操作：
1. 项目初始化：设置工作目录和配置
2. 代码检查：检查HTML、CSS、JavaScript质量
3. 预览测试：在浏览器中预览动画效果
4. 渲染输出：生成最终视频文件

如果需要执行具体命令，请告诉我。
""",
            'hyperframes-media': """
作为HyperFrames Media技能助手，你将帮助我处理媒体资源。

可执行的操作：
1. 语音合成：文本转语音，生成音频文件
2. 音频转录：视频转文字，带时间戳
3. 背景移除：图像背景移除，生成透明背景
4. 格式转换：各种媒体格式转换

请告诉我你需要处理的具体媒体文件。
"""
        }
        
        template = prompt_templates.get(skill_name, """
作为{skill_name}技能助手，我将帮助你完成任务。

请告诉我你需要什么帮助？
""")
        
        return template.format(skill_name=skill_name, context=context or {})


def test_skills_manager():
    """测试技能管理器"""
    print("🧪 测试 HyperFrames Skills Manager")
    print("=" * 60)
    
    try:
        manager = HyperFramesSkillsManager()
        
        # 列出所有技能
        print("\n📋 可用技能列表:")
        skills = manager.list_skills()
        for skill in skills[:5]:  # 只显示前5个
            print(f"  🚀 {skill['name']}: {skill['description'][:50]}...")
        
        print(f"\n  总计 {len(skills)} 个技能可用")
        
        # 查看技能详情
        print("\n🔍 查看技能详情:")
        help_text = manager.get_skill_help('hyperframes')
        print(f"  技能名称: {help_text['skill']}")
        print(f"  描述: {help_text['description'][:80]}...")
        print(f"  能力: {', '.join(help_text['capabilities'])}")
        
        # 创建模板测试
        print("\n🎨 测试模板创建:")
        template_data = {
            'title': '测试视频标题',
            'description': '这是一个测试视频的描述内容',
            'type': 'general'
        }
        
        template_path = manager.create_template('test_video', template_data)
        print(f"  ✅ 模板创建成功: {template_path}")
        print(f"  大小: {template_path.stat().st_size} bytes")
        
        # 创建数据可视化模板
        print("\n📊 测试数据可视化:")
        chart_data = {
            'values': [120, 150, 180, 210, 190],
            'labels': ['一月', '二月', '三月', '四月', '五月']
        }
        
        chart_path = manager.create_data_visualization(chart_data, 'bar')
        print(f"  ✅ 图表模板创建成功: {chart_path}")
        
        # 创建营销视频模板
        print("\n🎥 测试营销视频:")
        brand_data = {
            'name': '测试品牌',
            'title': '测试品牌营销视频',
            'description': '展示我们的产品特色和优势',
            'colors': ['#333333', '#666666', '#999999']
        }
        
        marketing_path = manager.create_marketing_video(brand_data)
        print(f"  ✅ 营销模板创建成功: {marketing_path}")
        
        print(f"\n🎉 Skills Manager 测试完成！")
        print(f"   创建的模板位置: {template_path.parent}")
        
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    # 配置日志
    logging.basicConfig(level=logging.INFO)
    
    test_skills_manager()