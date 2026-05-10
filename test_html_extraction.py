#!/usr/bin/env python3
# 测试网页内容提取

import requests
import re
import json

def fetch_and_analyze(url):
    """获取并分析网页内容"""
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
        'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
        'Accept-Encoding': 'gzip, deflate, br',
        'Connection': 'keep-alive',
    }
    
    print(f"获取网页: {url}")
    response = requests.get(url, headers=headers, timeout=10)
    
    print(f"状态码: {response.status_code}")
    print(f"内容长度: {len(response.text)} 字符")
    
    # 保存原始HTML以便分析
    with open("/workspace/koubo-ai/test_html_content.html", "w", encoding="utf-8") as f:
        f.write(response.text)
    
    html = response.text
    
    # 搜索可能的标题模式
    print("\n=== 标题搜索 ===")
    title_patterns = [
        r'"desc":"([^"]+)"',
        r'"title":"([^"]+)"',
        r'<title[^>]*>(.*?)</title>',
        r'<meta[^>]*property="og:title"[^>]*content="([^"]+)"',
        r'<meta[^>]*name="description"[^>]*content="([^"]+)"',
        r'"content":"([^"]+)"[^}]*"type":"title"',
        r'"description":"([^"]+)"',
        r'name="keywords"[^>]*content="([^"]+)"',
    ]
    
    for i, pattern in enumerate(title_patterns, 1):
        matches = re.findall(pattern, html)
        if matches:
            print(f"模式{i}找到匹配: {matches[:3]}")
    
    # 搜索作者信息
    print("\n=== 作者搜索 ===")
    author_patterns = [
        r'"nickname":"([^"]+)"',
        r'"author":"([^"]+)"',
        r'"authorInfo"[^}]*"nickName":"([^"]+)"',
        r'"uniqueId":"([^"]+)"',
        r'<meta[^>]*property="og:description"[^>]*content="([^"]+)"',
        r'"nickName":"([^"]+)"',
        r'"user"[^}]*"nickname":"([^"]+)"',
    ]
    
    for i, pattern in enumerate(author_patterns, 1):
        matches = re.findall(pattern, html)
        if matches:
            print(f"模式{i}找到匹配: {matches[:3]}")
    
    # 搜索标签
    print("\n=== 标签搜索 ===")
    hashtag_patterns = [
        r'"hashtagName":"([^"]+)"',
        r'#([^#\s]+)',
        r'"text":"#([^"]+)"',
        r'"challenge"[^}]*"chaName":"([^"]+)"',
    ]
    
    for i, pattern in enumerate(hashtag_patterns, 1):
        matches = re.findall(pattern, html)
        if matches:
            print(f"模式{i}找到匹配: {matches[:5]}")
    
    # 搜索JSON数据块
    print("\n=== JSON数据搜索 ===")
    json_patterns = [
        r'<script[^>]*id="RENDER_DATA"[^>]*>(.*?)</script>',
        r'<script[^>]*type="application/json"[^>]*>(.*?)</script>',
        r'window\.__INITIAL_STATE__\s*=\s*({.*?});',
        r'window\._SSR_DATA\s*=\s*({.*?});',
    ]
    
    for i, pattern in enumerate(json_patterns, 1):
        matches = re.findall(pattern, html, re.DOTALL)
        if matches:
            print(f"模式{i}找到JSON数据，长度: {len(matches[0])}")
            try:
                # 尝试解析JSON
                data = json.loads(matches[0])
                print(f"  成功解析JSON，类型: {type(data)}")
                # 搜索特定字段
                def search_json(obj, path=""):
                    if isinstance(obj, dict):
                        for key, value in obj.items():
                            new_path = f"{path}.{key}" if path else key
                            if "title" in key.lower() or "desc" in key.lower():
                                print(f"    找到标题字段: {new_path} = {str(value)[:100]}")
                            if "nick" in key.lower() or "author" in key.lower():
                                print(f"    找到作者字段: {new_path} = {str(value)[:100]}")
                            if "hashtag" in key.lower() or "challenge" in key.lower():
                                print(f"    找到标签字段: {new_path} = {str(value)[:100]}")
                            search_json(value, new_path)
                    elif isinstance(obj, list):
                        for idx, item in enumerate(obj):
                            search_json(item, f"{path}[{idx}]")
                
                search_json(data)
            except:
                print(f"  JSON解析失败")
    
    # 提取<title>标签内容
    title_match = re.search(r'<title[^>]*>(.*?)</title>', html)
    if title_match:
        print(f"\n<title>标签内容: {title_match.group(1)}")
    
    return html

if __name__ == "__main__":
    url = "https://v.douyin.com/jxInV52JS8g/"
    fetch_and_analyze(url)