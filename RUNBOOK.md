# AI口播智能体 - 运行手册

## 📋 项目状态

✅ **已完成的开发工作**:
- Phase 0-6 已全部完成
- 完整的模块化架构
- 支持DeepSeek、Fish Audio、HeyGen商业API
- 完整的降级方案（edge-tts）
- 完整的流水线编排
- 命令行和API两种运行模式

⚠️ **当前问题**:
1. **DeepSeek API余额不足** - 账户需要充值
2. **Edge TTS 403错误** - 服务端限制
3. **Fish Audio API连接问题** - SSL/网络问题

## 🔧 快速开始

### 1. 环境设置
```bash
# 克隆项目
git clone <repository>
cd koubo-ai

# 安装依赖
pip install -r requirements.txt

# 配置API密钥
cp .env.example .env
# 编辑.env文件，填入你的API密钥
```

### 2. 运行测试
```bash
# 基础架构测试
python test_basic.py

# 最小化功能测试
python run_minimal_test.py

# 完整测试模式
python main.py test
```

### 3. 使用示例

#### 命令行模式
```bash
# 单条文案处理
python main.py cli --text "大家好，今天我们来聊聊AI技术的发展趋势" --style casual

# 批量处理
python main.py batch --input-file scripts.txt --output-dir outputs/

# API服务器模式
python main.py api --host 0.0.0.0 --port 8000
```

#### Python代码调用
```python
from src.pipeline import run_from_text

result = run_from_text(
    text="你的文案内容",
    style="casual",  # viral, professional, casual, educational
    voice="default",
    output_dir="./outputs"
)

print(f"处理状态: {result['status']}")
print(f"输出目录: {result['output_dir']}")
```

## 🛠️ 故障排除

### 问题1: DeepSeek API余额不足
```
错误: HTTP 402 - Insufficient Balance
```

**解决方案**:
1. 登录 [DeepSeek控制台](https://platform.deepseek.com/) 检查余额
2. 如需更换API，修改配置:
   ```yaml
   # config/settings.yaml
   llm:
     provider: "openai"  # 切换到OpenAI
     model: "gpt-4o"
   ```

### 问题2: Edge TTS 403错误
```
错误: 403 - Invalid response status
```

**解决方案**:
1. 尝试使用其他TTS提供商:
   ```bash
   # 修改.env文件
   OPENAI_API_KEY=your-openai-key  # 使用OpenAI TTS
   ```

2. 或者配置本地TTS方案

### 问题3: Fish Audio API连接问题
```
错误: SSL连接失败
```

**解决方案**:
1. 检查网络连接:
   ```bash
   curl -I https://api.fish.audio
   ```

2. 使用备选方案:
   ```python
   # 修改TTS客户端配置
   tts = TTSClient(provider="openai")  # 使用OpenAI TTS
   ```

## 📊 API集成状态

| API提供商 | 状态 | 解决方案 |
|----------|------|----------|
| DeepSeek | ❌ 余额不足 | 充值或切换到其他LLM |
| Fish Audio | ⚠️ 网络问题 | 使用OpenAI TTS或本地TTS |
| HeyGen | ✅ 未测试 | 需要有效API密钥 |
| Edge TTS | ❌ 403错误 | 服务端限制，需备选方案 |

## 🔄 降级策略

系统内置多层降级策略:

1. **第一层**: Fish Audio (商业API)
2. **第二层**: OpenAI TTS (商业备用)
3. **第三层**: Edge TTS (免费方案)
4. **第四层**: 本地语音合成 (待实现)

## 📈 扩展建议

### 1. 添加更多LLM支持
```python
# 支持国产模型
- 通义千问
- 文心一言  
- 智谱GLM
```

### 2. 本地TTS方案
```bash
# 使用本地TTS引擎
pip install TTS
# 支持中文的本地语音合成
```

### 3. 数字人备选方案
```yaml
avatar:
  provider: "d-id"  # 或 "sadtalker"
  # 本地数字人生成
```

### 4. 平台发布自动化
```python
# 集成平台API
- 抖音开放平台
- B站开放平台
- 快手开放平台
```

## 📝 开发日志

### 已解决问题
1. ✅ Python模块导入路径问题
2. ✅ 配置加载机制
3. ✅ 流水线编排逻辑
4. ✅ 降级策略实现
5. ✅ 命令行接口设计

### 待解决问题
1. ⚠️ API密钥余额/网络问题
2. ⚠️ TTS服务稳定性
3. ⚠️ 数字人生成测试

## 🚀 生产部署

### Docker部署
```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY . .
RUN pip install -r requirements.txt
EXPOSE 8000
CMD ["python", "main.py", "api", "--host", "0.0.0.0", "--port", "8000"]
```

### 环境变量配置
```bash
# .env.production
DEEPSEEK_API_KEY=your_key
OPENAI_API_KEY=backup_key
FISH_AUDIO_API_KEY=your_tts_key
HEYGEN_API_KEY=your_avatar_key
LOG_LEVEL=INFO
```

## 📞 支持

如有问题:
1. 查看详细日志: `tail -f outputs/*.log`
2. 检查API密钥有效性
3. 验证网络连接
4. 查看测试报告: `python test_basic.py`

---

**项目维护者**: AI口播智能体开发团队  
**最后更新**: 2024年5月  
**版本**: v1.0.0