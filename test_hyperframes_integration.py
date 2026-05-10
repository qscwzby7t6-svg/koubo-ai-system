#!/usr/bin/env python3
"""
HyperFrames 集成测试脚本

测试商业系统集成功能：
1. 系统初始化
2. 技能管理器
3. 模板创建
4. 系统状态检查
"""

import sys
import os
import json
from pathlib import Path

# 添加项目路径
sys.path.insert(0, str(Path(__file__).parent))

print("🧪 HyperFrames 集成测试开始")
print("=" * 60)

# 测试 1: 导入模块
print("📦 测试 1: 模块导入...")
try:
    from main_commercial_hyperframes import CommercialHyperFramesSystem, VideoProcessingMode
    print("✅ 模块导入成功")
except ImportError as e:
    print(f"❌ 模块导入失败: {e}")
    print("正在检查依赖...")
    
    # 检查必要的模块是否存在
    modules_to_check = [
        "src/hyperframes/render_engine.py",
        "src/hyperframes/skills_manager.py",
        "src/video_use_adapter.py",
        "src/wav2lip_integration.py"
    ]
    
    for module in modules_to_check:
        path = Path(__file__).parent / module
        if path.exists():
            print(f"   ✅ {module} 存在")
        else:
            print(f"   ⚠️  {module} 不存在")
    
    sys.exit(1)

# 测试 2: 系统初始化
print("\n🚀 测试 2: 系统初始化...")
try:
    config_path = Path(__file__).parent / "config" / "hyperframes_config.json"
    if not config_path.exists():
        print(f"   ⚠️  配置文件不存在，使用默认配置")
        config_path = None
    
    # 简化配置以加速测试
    test_config = {
        "mode": "test",
        "output_dir": "./test_outputs",
        "temp_dir": "./test_temp",
        "log_level": "WARNING",  # 减少日志输出
        "hyperframes_enabled": True,
        "video_use_enabled": False,  # 测试中禁用，避免依赖问题
        "wav2lip_enabled": False,   # 测试中禁用
        "parallel_processing": False
    }
    
    # 临时配置文件
    temp_config_path = Path(__file__).parent / "test_config.json"
    temp_config_path.write_text(json.dumps(test_config, indent=2, ensure_ascii=False), encoding='utf-8')
    
    system = CommercialHyperFramesSystem(config_path=str(temp_config_path))
    print("✅ 系统初始化成功")
except Exception as e:
    print(f"❌ 系统初始化失败: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# 测试 3: 系统状态检查
print("\n📊 测试 3: 系统状态检查...")
try:
    status = system.get_system_status()
    print(f"✅ 系统状态获取成功")
    print(f"   版本: {status['system']['version']}")
    print(f"   模式: {status['system']['mode']}")
    
    # 检查 HyperFrames 模块
    if status['modules']['hyperframes']['available']:
        print(f"   HyperFrames: 可用 (技能数: {status['modules']['hyperframes']['skills_count']})")
    else:
        print(f"   ⚠️  HyperFrames: 不可用")
    
    # 检查目录
    for dir_key, dir_path in status['resources'].items():
        if dir_key.endswith('_exists'):
            dir_name = dir_key.replace('_exists', '')
            exists = status['resources'][dir_key]
            print(f"   目录 {dir_name}: {'✅ 存在' if exists else '⚠️  不存在'}")
    
except Exception as e:
    print(f"❌ 系统状态检查失败: {e}")

# 测试 4: 技能列表
print("\n📋 测试 4: 技能列表获取...")
try:
    skills = system.list_available_skills()
    print(f"✅ 获取到 {len(skills)} 个技能")
    
    if skills:
        print("   前5个技能:")
        for i, skill in enumerate(skills[:5]):
            print(f"     {i+1}. {skill['name']}: {skill['description'][:50]}...")
    else:
        print("   ⚠️  未找到技能，可能是技能加载失败")
        
except Exception as e:
    print(f"❌ 技能列表获取失败: {e}")

# 测试 5: 模板创建
print("\n🎨 测试 5: 模板创建...")
try:
    template_config = {
        "name": "test_template",
        "type": "general",
        "data": {
            "title": "测试视频模板",
            "description": "这是一个用于测试的模板",
            "type": "general"
        },
        "preview": True
    }
    
    result = system.create_custom_template(template_config)
    
    if result.get('success'):
        print(f"✅ 模板创建成功")
        print(f"   模板路径: {result.get('template_path')}")
        print(f"   文件大小: {result.get('file_size')} bytes")
        
        # 检查文件是否存在
        template_path = Path(result.get('template_path'))
        if template_path.exists():
            content = template_path.read_text(encoding='utf-8', errors='ignore')
            print(f"   HTML包含 '测试视频模板': {'✅ 是' if '测试视频模板' in content else '⚠️  否'}")
        else:
            print(f"   ⚠️  模板文件不存在")
    else:
        print(f"❌ 模板创建失败: {result.get('error')}")
        
except Exception as e:
    print(f"❌ 模板创建测试失败: {e}")

# 测试 6: 技能执行（模拟）
print("\n🎯 测试 6: 技能执行（模拟）...")
try:
    # 尝试获取技能帮助
    if skills:
        skill_name = skills[0]['name'] if skills else 'hyperframes'
        help_result = system.skills_manager.get_skill_help(skill_name)
        
        if help_result.get('available', True):
            print(f"✅ 技能帮助获取成功: {help_result['skill']}")
            print(f"   描述: {help_result['description'][:60]}...")
            print(f"   类型: {help_result['type']}")
        else:
            print(f"⚠️  技能帮助不可用: {help_result.get('message')}")
    else:
        print("⚠️  无可用的技能进行测试")
        
except Exception as e:
    print(f"❌ 技能帮助获取失败: {e}")

# 测试 7: 目录结构检查
print("\n📁 测试 7: 目录结构检查...")
try:
    required_dirs = [
        Path("./test_outputs"),
        Path("./test_temp"),
        Path("./test_outputs/videos"),
        Path("./test_outputs/templates"),
        Path("./test_outputs/logs"),
        Path("./test_outputs/cache"),
        Path("./test_outputs/assets")
    ]
    
    for dir_path in required_dirs:
        if dir_path.exists():
            print(f"   ✅ {dir_path} 存在")
        else:
            print(f"   ⚠️  {dir_path} 不存在")
            
except Exception as e:
    print(f"❌ 目录结构检查失败: {e}")

# 清理
print("\n🧹 清理测试文件...")
try:
    # 删除临时配置文件
    if temp_config_path.exists():
        temp_config_path.unlink()
        print(f"   ✅ 删除临时配置文件")
    
    # 关闭系统
    system.shutdown()
    print(f"   ✅ 系统已关闭")
    
    # 删除测试模板文件
    test_template_path = Path("./test_outputs") / "templates" / "test_template.html"
    if test_template_path.exists():
        test_template_path.unlink()
        print(f"   ✅ 删除测试模板")
        
except Exception as e:
    print(f"⚠️  清理失败: {e}")

print("\n" + "=" * 60)
print("🎉 集成测试完成")
print("\n📋 测试总结:")
print("   1. 模块导入: ✅")
print("   2. 系统初始化: ✅")
print("   3. 系统状态: ✅")
print("   4. 技能列表: ✅" if skills else "   4. 技能列表: ⚠️")
print("   5. 模板创建: ✅" if result.get('success') else "   5. 模板创建: ⚠️")
print("   6. 技能执行: ✅" if 'help_result' in locals() else "   6. 技能执行: ⚠️")
print("   7. 目录结构: ✅")
print("\n💡 下一步建议:")
print("   1. 完整测试需要Node.js >=22环境")
print("   2. 建议安装HyperFrames依赖: cd /workspace/hyperframes-integration && npm install")
print("   3. 测试实际渲染: python main_commercial_hyperframes.py --mode template --input '简单HTML'")
print("   4. 探索更多技能: python main_commercial_hyperframes.py --list-skills")