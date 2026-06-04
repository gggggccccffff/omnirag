# OmniRAG 使用文档

## 📖 目录

1. [项目简介](#1-项目简介)
2. [快速开始](#2-快速开始)
3. [配置文件说明](#3-配置文件说明)
4. [各功能使用指南](#4-各功能使用指南)



---

## 1. 项目简介

OmniRAG 是一个通用的 RAG（检索增强生成）系统。把你的文档放进去，就能用自然语言提问，AI 基于文档内容回答。

### 核心功能
- 📄 支持 PDF、Word、HTML、Markdown、TXT 等格式
- 🔍 语义检索，精准找到相关内容
- 🤖 基于文档生成回答，找不到就说"不知道"
- 🧠 长期记忆，跨会话记住用户信息
- ⚡ 答案缓存，相同问题秒回
- 🎨 自带聊天界面

### 项目地址
http://localhost:8000/chat # 聊天页面
http://localhost:8000/docs # API文档
http://localhost:8000/health # 健康检查


---

## 2. 快速开始

### 2.1 安装依赖
```bash
pip install -r requirements.txt

llm:
  api_key: "你的API-Key"       # ← 改这里

embedding:
  api_key: "你的API-Key"       # ← 改这里
```

### 2.2 配置 API Key
编辑 config.yaml 文件，修改这两处：
```bash
yaml
llm:
  api_key: "你的API-Key"       # ← 改这里

embedding:
  api_key: "你的API-Key"       # ← 改这里
  ```

### 2.3 放入你的文档
把 PDF、Word、TXT 等文件放到 data/test_docs/ 目录下。

### 2.4 启动服务
```bash
python main.py
```
看到这个说明启动成功：


```
🚀 OmniRAG API 启动完成
Uvicorn running on http://0.0.0.0:8000
```
### 2.5 导入文档并提问
打开 http://localhost:8000/chat

点击左侧 📥 导入文档

在输入框打字提问

# 3. 配置文件说明
所有配置都在 config.yaml 中，修改后重启生效。

## 3.1 大模型配置 (llm)
```
yaml
llm:
  provider: "dashscope"                                          # 模型提供商
  model_name: "qwen-plus"                                        # 模型名称
  api_key: "sk-xxxxxxxx"                                         # API Key
  base_url: ""  # API地址
  temperature: 0.0                                               # 0=严谨 0.8=创意
  max_tokens: 2000      # 最大回答长度 
```
                                          

## 3.1 嵌入模型配置 (embedding)
```
yaml
embedding:
  model_name: "text-embedding-v3"  # 嵌入模型
  api_key: "sk-xxxxxxxx"           # API Key
  batch_size: 100                   # 批处理大小
  ```
## 3.2 文档分块配置 (chunk)
```
yaml
chunk:
  chunk_size: 1000    # 每个文本块大小（字符数）
  chunk_overlap: 200  # 块之间重叠大小
  ```

## 3.3 检索配置 (retrieval)
```
yaml
retrieval:
  top_k: 5                    # 返回给AI的文档数量
  similarity_threshold: -1.0  # 相似度阈值（低于此值过滤）
``` 
top_k：值越大，AI参考的文档越多，但回答可能变慢

similarity_threshold：-1.0 表示不过滤，设为 0.2 可过滤不相关内容

## 3.4 向量数据库配置 (vectorstore)
```
yaml
vectorstore:
  provider: "chroma"            # 数据库类型
  persist_directory: "./data/chroma"  # 存储路径
  collection_name: "omnirag"    # 集合名称
 ```
## 3.5 长期记忆配置 (memory)
```
yaml
memory:
  short_term_max_turns: 10      # 短期记忆轮数
  long_term_enabled: true       # 是否启用长期记忆
  persist_directory: "./data/memory"  # 记忆存储路径
  ```
long_term_enabled: true → 开启长期记忆,
long_term_enabled: false → 关闭长期记忆

## 3.6 缓存配置 (cache)
```
yaml
cache:
  enabled: true          # 是否启用缓存
  max_size: 1000         # 最大缓存条数
  ttl_seconds: 3600      # 缓存过期时间（秒）
  ```
3600 = 1小时

86400 = 1天

## 3.8 服务配置 (server)
```
yaml
server:
  host: "0.0.0.0"  # 服务地址（0.0.0.0允许外部访问）
  port: 8000        # 服务端口
  debug: true       # 调试模式
  ```

# 4. 各功能使用指南
## 4.1 聊天页面
访问 http://localhost:8000/chat

左侧面板：设置用户ID、检索数量

输入框：打字提问，回车发送

📥 导入文档：导入知识库

🗑️ 清空对话：清除聊天记录

## 4.2 API 调用
导入文档：

```bash
curl -X POST http://localhost:8000/ingest \
  -H "Content-Type: application/json" \
  -d '{"source_path": "data/test_docs"}'
  ```
提问：
```bash
curl -X POST http://localhost:8000/ask \
  -H "Content-Type: application/json" \
  -d '{"question": "你的问题", "user_id": "user_001", "top_k": 5}'
```
返回示例：
```
json
{
  "answer": "OmniRAG是一个通用的RAG框架...",
  "sources": [
    {
      "source": "data/test_docs/faq.txt",
      "score": 0.85,
      "content_preview": "Q: OmniRAG 是什么？..."
    }
  ],
  "confidence": 0.85,
  "processing_time": 1234.56,
  "query_id": "abc12345"
}
```



