#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
社交媒体发布辅助脚本
生成时间: 2026-05-09 13:20:04
"""

import os
import json
import sys
from pathlib import Path
from datetime import datetime

def load_metadata():
    """加载发布元数据"""
    metadata_path = Path(__file__).parent / "publish_metadata.json"
    with open(metadata_path, "r", encoding="utf-8") as f:
        return json.load(f)

def show_platform_guide(metadata, platform):
    """显示平台发布指南"""
    if platform in metadata["platform_guides"]:
        guide = metadata["platform_guides"][platform]
        print(f"\n=== {guide['platform']}发布指南 ===")
        
        print("\n📋 准备工作:")
        for step in guide.get("preparation", []):
            print(f"  {step}")
        
        print("\n🚀 上传步骤:")
        for i, step in enumerate(guide.get("upload_steps", []), 1):
            print(f"  {step}")
        
        print("\n💡 优化建议:")
        for tip in guide.get("optimization_tips", []):
            print(f"  • {tip}")
        
        print("\n⏰ 发布时间建议:")
        for suggestion in guide.get("timing_suggestions", []):
            print(f"  • {suggestion}")
        
        print("\n⚠️ 常见问题:")
        for issue in guide.get("common_issues", []):
            print(f"  • {issue}")
    else:
        print(f"未找到平台: {platform}")

def main():
    metadata = load_metadata()
    
    print("=" * 60)
    print("社交媒体发布辅助系统")
    print("=" * 60)
    
    print(f"\n📁 发布包目录: {Path(__file__).parent}")
    print(f"🎬 视频文件: {metadata['video_info']['name']}")
    print(f"📝 标题: {metadata['video_info']['title']}")
    print(f"📋 描述: {metadata['video_info']['description'][:100]}...")
    print(f"🏷️ 标签: {', '.join(metadata['video_info']['tags'])}")
    
    print(f"\n🎯 支持平台 ({len(metadata['platform_guides'])}个):")
    for platform_code, guide in metadata['platform_guides'].items():
        print(f"  • {guide['platform']} ({platform_code})")
    
    print("\n📋 快速开始:")
    quick_start = metadata['quick_start']
    print(f"  预计总时间: {quick_start['total_estimated_time']}")
    print(f"  推荐顺序: {', '.join(quick_start['recommended_order'])}")
    
    while True:
        print("\n" + "=" * 60)
        print("选择操作:")
        print("  1. 查看所有平台发布指南")
        print("  2. 查看特定平台指南")
        print("  3. 标记已完成平台")
        print("  4. 生成发布报告")
        print("  5. 退出")
        
        choice = input("\n请输入选项 (1-5): ").strip()
        
        if choice == "1":
            for platform in metadata['platform_guides'].keys():
                show_platform_guide(metadata, platform)
                input("\n按回车继续...")
        
        elif choice == "2":
            platforms = list(metadata['platform_guides'].keys())
            print("\n可用平台:", ", ".join(platforms))
            selected = input("请输入平台代码: ").strip()
            if selected in platforms:
                show_platform_guide(metadata, selected)
            else:
                print("无效的平台代码")
        
        elif choice == "3":
            # 记录完成状态
            completed_path = Path(__file__).parent / "completed.json"
            if not completed_path.exists():
                completed = {}
            else:
                with open(completed_path, "r", encoding="utf-8") as f:
                    completed = json.load(f)
            
            platform = input("请输入已完成的平台代码: ").strip()
            if platform in metadata['platform_guides']:
                completed[platform] = {
                    "completed_at": f"{datetime.now().isoformat()}",
                    "status": "done"
                }
                with open(completed_path, "w", encoding="utf-8") as f:
                    json.dump(completed, f, indent=2, ensure_ascii=False)
                print(f"已标记 {platform} 为完成")
            else:
                print("无效的平台代码")
        
        elif choice == "4":
            # 生成发布报告
            report_path = Path(__file__).parent / "publish_report.md"
            with open(report_path, "w", encoding="utf-8") as f:
                f.write(f"# 发布报告\n")
                f.write(f"生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
                
                f.write("## 视频信息\n")
                f.write(f"- 标题: {metadata['video_info']['title']}\n")
                f.write(f"- 描述: {metadata['video_info']['description']}\n")
                f.write(f"- 标签: {', '.join(metadata['video_info']['tags'])}")
                
                f.write("\n\n## 发布状态\n")
                f.write("| 平台 | 状态 | 完成时间 |\n")
                f.write("|------|------|----------|\n")
                
                completed_path = Path(__file__).parent / "completed.json"
                if completed_path.exists():
                    with open(completed_path, "r", encoding="utf-8") as cf:
                        completed = json.load(cf)
                    
                    for platform in metadata['platform_guides'].keys():
                        status = completed.get(platform, {}).get("status", "pending")
                        time = completed.get(platform, {}).get("completed_at", "")
                        f.write(f"| {metadata['platform_guides'][platform]['platform']} | {status} | {time} |\n")
                
                else:
                    for platform, guide in metadata['platform_guides'].items():
                        f.write(f"| {guide['platform']} | pending | |\n")
            
            print(f"发布报告已生成: {report_path}")
        
        elif choice == "5":
            print("退出系统")
            break
        
        else:
            print("无效选项")

if __name__ == "__main__":
    main()
