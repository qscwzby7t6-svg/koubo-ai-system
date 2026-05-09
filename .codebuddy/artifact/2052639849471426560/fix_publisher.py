#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
修复social_media_publisher.py中的语法错误
"""

import re

def fix_social_media_publisher():
    """修复发布器文件"""
    file_path = "/workspace/koubo-ai/src/publisher/social_media_publisher.py"
    
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 找到问题部分
    # 问题在 _create_publish_script 方法的 f-string 中
    pattern = r'def _create_publish_script\(.*?\):.*?script_content = f\'\'\'(.*?)\'\'\''
    match = re.search(pattern, content, re.DOTALL)
    
    if not match:
        print("未找到需要修复的部分")
        return
    
    # 提取脚本内容
    script_content = match.group(1)
    
    # 修复三重引号问题
    # 检查是否有未闭合的三重引号
    triple_quote_count = script_content.count("'''")
    if triple_quote_count % 2 != 0:
        print(f"发现未闭合的三重引号：出现次数 {triple_quote_count}")
    
    # 简化修复：用另一种方式生成脚本
    new_method = '''    def _create_publish_script(self, output_dir: Path, metadata: Dict[str, Any]) -> Path:
        """创建发布辅助脚本"""
        
        import os
        from datetime import datetime
        
        # 直接构建脚本内容，避免复杂的f-string
        script_lines = []
        script_lines.append('#!/usr/bin/env python3')
        script_lines.append('# -*- coding: utf-8 -*-')
        script_lines.append('"""')
        script_lines.append('社交媒体发布辅助脚本')
        script_lines.append(f'生成时间: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}')
        script_lines.append('"""')
        script_lines.append('')
        script_lines.append('import os')
        script_lines.append('import json')
        script_lines.append('import sys')
        script_lines.append('from pathlib import Path')
        script_lines.append('')
        script_lines.append('def load_metadata():')
        script_lines.append('    """加载发布元数据"""')
        script_lines.append('    metadata_path = Path(__file__).parent / "publish_metadata.json"')
        script_lines.append('    with open(metadata_path, "r", encoding="utf-8") as f:')
        script_lines.append('        return json.load(f)')
        script_lines.append('')
        script_lines.append('def show_platform_guide(metadata, platform):')
        script_lines.append('    """显示平台发布指南"""')
        script_lines.append('    if platform in metadata["platform_guides"]:')
        script_lines.append('        guide = metadata["platform_guides"][platform]')
        script_lines.append('        print(f"\\\\n=== {guide[\'platform\']}发布指南 ===")')
        script_lines.append('        ')
        script_lines.append('        print("\\\\n📋 准备工作:")')
        script_lines.append('        for step in guide.get("preparation", []):')
        script_lines.append('            print(f"  {step}")')
        script_lines.append('        ')
        script_lines.append('        print("\\\\n🚀 上传步骤:")')
        script_lines.append('        for i, step in enumerate(guide.get("upload_steps", []), 1):')
        script_lines.append('            print(f"  {step}")')
        script_lines.append('        ')
        script_lines.append('        print("\\\\n💡 优化建议:")')
        script_lines.append('        for tip in guide.get("optimization_tips", []):')
        script_lines.append('            print(f"  • {tip}")')
        script_lines.append('        ')
        script_lines.append('        print("\\\\n⏰ 发布时间建议:")')
        script_lines.append('        for suggestion in guide.get("timing_suggestions", []):')
        script_lines.append('            print(f"  • {suggestion}")')
        script_lines.append('        ')
        script_lines.append('        print("\\\\n⚠️ 常见问题:")')
        script_lines.append('        for issue in guide.get("common_issues", []):')
        script_lines.append('            print(f"  • {issue}")')
        script_lines.append('    else:')
        script_lines.append('        print(f"未找到平台: {platform}")')
        script_lines.append('')
        script_lines.append('def main():')
        script_lines.append('    metadata = load_metadata()')
        script_lines.append('    ')
        script_lines.append('    print("=" * 60)')
        script_lines.append('    print("社交媒体发布辅助系统")')
        script_lines.append('    print("=" * 60)')
        script_lines.append('    ')
        script_lines.append('    print(f"\\\\n📁 发布包目录: {Path(__file__).parent}")')
        script_lines.append('    print(f"🎬 视频文件: {metadata[\'video_info\'][\'name\']}")')
        script_lines.append('    print(f"📝 标题: {metadata[\'video_info\'][\'title\']}")')
        script_lines.append('    print(f"📋 描述: {metadata[\'video_info\'][\'description\'][:100]}...")')
        script_lines.append('    print(f"🏷️ 标签: {\\', \\'.join(metadata[\\'video_info\\'][\\'tags\\'])}")')
        script_lines.append('    ')
        script_lines.append('    print(f"\\\\n🎯 支持平台 ({len(metadata[\'platform_guides\'])}个):")')
        script_lines.append('    for platform_code, guide in metadata[\'platform_guides\'].items():')
        script_lines.append('        print(f"  • {guide[\'platform\']} ({platform_code})")')
        script_lines.append('    ')
        script_lines.append('    print("\\\\n📋 快速开始:")')
        script_lines.append('    quick_start = metadata[\'quick_start\']')
        script_lines.append('    print(f"  预计总时间: {quick_start[\'total_estimated_time\']}")')
        script_lines.append('    print(f"  推荐顺序: {\\', \\'.join(quick_start[\\'recommended_order\\'])}")')
        script_lines.append('    ')
        script_lines.append('    while True:')
        script_lines.append('        print("\\\\n" + "=" * 60)')
        script_lines.append('        print("选择操作:")')
        script_lines.append('        print("  1. 查看所有平台发布指南")')
        script_lines.append('        print("  2. 查看特定平台指南")')
        script_lines.append('        print("  3. 标记已完成平台")')
        script_lines.append('        print("  4. 生成发布报告")')
        script_lines.append('        print("  5. 退出")')
        script_lines.append('        ')
        script_lines.append('        choice = input("\\\\n请输入选项 (1-5): ").strip()')
        script_lines.append('        ')
        script_lines.append('        if choice == "1":')
        script_lines.append('            for platform in metadata[\'platform_guides\'].keys():')
        script_lines.append('                show_platform_guide(metadata, platform)')
        script_lines.append('                input("\\\\n按回车继续...")')
        script_lines.append('        ')
        script_lines.append('        elif choice == "2":')
        script_lines.append('            platforms = list(metadata[\'platform_guides\'].keys())')
        script_lines.append('            print("\\\\n可用平台:", ", ".join(platforms))')
        script_lines.append('            selected = input("请输入平台代码: ").strip()')
        script_lines.append('            if selected in platforms:')
        script_lines.append('                show_platform_guide(metadata, selected)')
        script_lines.append('            else:')
        script_lines.append('                print("无效的平台代码")')
        script_lines.append('        ')
        script_lines.append('        elif choice == "3":')
        script_lines.append('            # 记录完成状态')
        script_lines.append('            completed_path = Path(__file__).parent / "completed.json"')
        script_lines.append('            if not completed_path.exists():')
        script_lines.append('                completed = {}')
        script_lines.append('            else:')
        script_lines.append('                with open(completed_path, "r", encoding="utf-8") as f:')
        script_lines.append('                    completed = json.load(f)')
        script_lines.append('            ')
        script_lines.append('            platform = input("请输入已完成的平台代码: ").strip()')
        script_lines.append('            if platform in metadata[\'platform_guides\']:')
        script_lines.append('                completed[platform] = {')
        script_lines.append('                    "completed_at": f"{datetime.now().isoformat()}",')
        script_lines.append('                    "status": "done"')
        script_lines.append('                }')
        script_lines.append('                with open(completed_path, "w", encoding="utf-8") as f:')
        script_lines.append('                    json.dump(completed, f, indent=2, ensure_ascii=False)')
        script_lines.append('                print(f"已标记 {platform} 为完成")')
        script_lines.append('            else:')
        script_lines.append('                print("无效的平台代码")')
        script_lines.append('        ')
        script_lines.append('        elif choice == "4":')
        script_lines.append('            # 生成发布报告')
        script_lines.append('            report_path = Path(__file__).parent / "publish_report.md"')
        script_lines.append('            with open(report_path, "w", encoding="utf-8") as f:')
        script_lines.append('                f.write(f"# 发布报告\\\\n")')
        script_lines.append('                f.write(f"生成时间: {datetime.now().strftime(\\'%Y-%m-%d %H:%M:%S\\')}\\\\n\\\\n")')
        script_lines.append('                ')
        script_lines.append('                f.write("## 视频信息\\\\n")')
        script_lines.append('                f.write(f"- 标题: {metadata[\\'video_info\\'][\\'title\\']}\\\\n")')
        script_lines.append('                f.write(f"- 描述: {metadata[\\'video_info\\'][\\'description\\']}\\\\n")')
        script_lines.append('                f.write(f"- 标签: {\\', \\'.join(metadata[\\'video_info\\'][\\'tags\\'])}")')
        script_lines.append('                ')
        script_lines.append('                f.write("\\\\n\\\\n## 发布状态\\\\n")')
        script_lines.append('                f.write("| 平台 | 状态 | 完成时间 |\\\\n")')
        script_lines.append('                f.write("|------|------|----------|\\\\n")')
        script_lines.append('                ')
        script_lines.append('                completed_path = Path(__file__).parent / "completed.json"')
        script_lines.append('                if completed_path.exists():')
        script_lines.append('                    with open(completed_path, "r", encoding="utf-8") as cf:')
        script_lines.append('                        completed = json.load(cf)')
        script_lines.append('                    ')
        script_lines.append('                    for platform in metadata[\'platform_guides\'].keys():')
        script_lines.append('                        status = completed.get(platform, {}).get("status", "pending")')
        script_lines.append('                        time = completed.get(platform, {}).get("completed_at", "")')
        script_lines.append('                        f.write(f"| {metadata[\'platform_guides\'][platform][\'platform\']} | {status} | {time} |\\\\n")')
        script_lines.append('                ')
        script_lines.append('                else:')
        script_lines.append('                    for platform, guide in metadata[\'platform_guides\'].items():')
        script_lines.append('                        f.write(f"| {guide[\'platform\']} | pending | |\\\\n")')
        script_lines.append('            ')
        script_lines.append('            print(f"发布报告已生成: {report_path}")')
        script_lines.append('        ')
        script_lines.append('        elif choice == "5":')
        script_lines.append('            print("退出系统")')
        script_lines.append('            break')
        script_lines.append('        ')
        script_lines.append('        else:')
        script_lines.append('            print("无效选项")')
        script_lines.append('')
        script_lines.append('if __name__ == "__main__":')
        script_lines.append('    main()')
        
        script_content = "\\n".join(script_lines)
        
        script_path = output_dir / "publish_assistant.py"
        with open(script_path, "w", encoding="utf-8") as f:
            f.write(script_content)
        
        # 设置执行权限
        os.chmod(script_path, 0o755)
        
        return script_path'''
    
    # 替换原方法
    old_method_pattern = r'def _create_publish_script\(self, output_dir: Path, metadata: Dict\[str, Any\]\) -> Path:.*?return script_path'
    new_content = re.sub(old_method_pattern, new_method, content, flags=re.DOTALL)
    
    # 写回文件
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(new_content)
    
    print("✅ 已修复social_media_publisher.py文件")

if __name__ == "__main__":
    fix_social_media_publisher()