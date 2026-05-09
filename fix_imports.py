#!/usr/bin/env python3
"""修复模块导入路径"""
import os
import re
from pathlib import Path

def fix_import_in_file(file_path, replacements):
    """修复文件中的导入语句"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        original_content = content
        
        for old_pattern, new_pattern in replacements:
            # 使用正则表达式确保精确匹配
            pattern = re.compile(r'^' + re.escape(old_pattern), re.MULTILINE)
            content = pattern.sub(new_pattern, content)
        
        if content != original_content:
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)
            print(f"  ✅ 修复: {file_path.name}")
            return True
        else:
            print(f"  ⏩ 无需修复: {file_path.name}")
            return False
    except Exception as e:
        print(f"  ❌ 修复失败 {file_path.name}: {e}")
        return False

def main():
    print("🔧 修复模块导入路径")
    print("=" * 60)
    
    # 项目根目录
    project_root = Path(__file__).parent
    src_dir = project_root / "src"
    
    # 需要修复的文件列表
    files_to_fix = [
        ("src/script_processor/semantic_rewriter.py", [
            ("from common.llm_client import get_llm_client", "from ..common.llm_client import get_llm_client"),
            ("from ..common.llm_client import get_llm_client", "from ..common.llm_client import get_llm_client"),
        ]),
        ("src/audio_processor/tts_client.py", [
            ("from common.config import get_tts_config", "from ..common.config import get_tts_config"),
            ("from ..common.config import get_tts_config", "from ..common.config import get_tts_config"),
        ]),
        ("src/video_generator/heygen_client.py", [
            ("from common.config import get_avatar_config", "from ..common.config import get_avatar_config"),
            ("from ..common.config import get_avatar_config", "from ..common.config import get_avatar_config"),
        ]),
        ("src/publisher/semi_auto_publisher.py", [
            ("from common.config import get_config", "from ..common.config import get_config"),
            ("from ..common.config import get_config", "from ..common.config import get_config"),
        ]),
        ("src/post_processor/video_composer.py", [
            ("from common.config import get_video_config", "from ..common.config import get_video_config"),
            ("from ..common.config import get_video_config", "from ..common.config import get_video_config"),
        ]),
    ]
    
    # 修复文件
    fixed_count = 0
    for rel_path, replacements in files_to_fix:
        file_path = project_root / rel_path
        if file_path.exists():
            print(f"\n处理: {rel_path}")
            if fix_import_in_file(file_path, replacements):
                fixed_count += 1
        else:
            print(f"❌ 文件不存在: {rel_path}")
    
    # 创建__init__.py文件确保模块识别
    print(f"\n📁 确保模块结构...")
    init_files = [
        src_dir / "common" / "__init__.py",
        src_dir / "script_processor" / "__init__.py",
        src_dir / "audio_processor" / "__init__.py",
        src_dir / "video_generator" / "__init__.py",
        src_dir / "post_processor" / "__init__.py",
        src_dir / "publisher" / "__init__.py",
    ]
    
    for init_file in init_files:
        if not init_file.exists():
            init_file.parent.mkdir(parents=True, exist_ok=True)
            init_file.write_text('"""模块初始化文件"""\n')
            print(f"  ✅ 创建: {init_file.relative_to(project_root)}")
    
    print(f"\n" + "=" * 60)
    print(f"📊 修复完成:")
    print(f"  修复文件数: {fixed_count}/{len(files_to_fix)}")
    print(f"  确保模块结构: ✅")
    print("=" * 60)
    
    # 测试修复结果
    print(f"\n🧪 测试修复结果...")
    try:
        import sys
        sys.path.insert(0, str(project_root))
        
        # 测试导入
        test_imports = [
            "from src.common.config import get_config",
            "from src.script_processor.semantic_rewriter import SemanticRewriter",
            "from src.audio_processor.tts_client import TTSClient",
            "from src.pipeline import KouboAIPipeline",
        ]
        
        for import_stmt in test_imports:
            try:
                exec(import_stmt)
                print(f"  ✅ {import_stmt}")
            except Exception as e:
                print(f"  ❌ {import_stmt}: {e}")
                
    except Exception as e:
        print(f"  ❌ 测试失败: {e}")

if __name__ == "__main__":
    main()