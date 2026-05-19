# Godot Agent
Agent for Godot development, implement RAG for official docs, build skills based on the docs, etc.
Godot 开发智能体，基于官方文档实现 RAG 系统，构建开发技能等。

## Local Environment
## 本地环境
- Macbook Pro M5 Pro 48GB
- LM Studio/oMLX/vMLX
- Python 3.13
- Godot 4.6.2 /Applications/Godot_mono.app/Contents/MacOS/Godot

## Project Plan
## 项目计划

### Phase 1: RAG Knowledge System
### 第一阶段：RAG 知识库系统
- Fetch official docs for Godot 4.6 from https://docs.godotengine.org/en/stable/ (HTML format)
  从 https://docs.godotengine.org/en/stable/ 获取 Godot 4.6 官方文档（HTML 格式）
- Choose embedding model and vector DB for RAG, e.g., OpenAI's Embedding API and ChromaDB
  选择适合 RAG 的嵌入模型和向量数据库，如 OpenAI Embedding API 和 ChromaDB
- Embed docs and store in vector DB with the help of the embedding model
  利用嵌入模型对文档进行向量化并存储到向量数据库
- Build knowledge Q&A system to improve development accuracy
  构建知识问答系统，提高开发准确率

### Phase 2: Skill Generation
### 第二阶段：技能生成
- Build domain-specific skills based on RAG knowledge base
  基于 RAG 知识库构建领域专用技能
- Implement 2D development skills (sprites, physics, UI, etc.)
  实现 2D 开发技能（精灵、物理、UI 等）
- Implement 3D development skills (meshes, lighting, animation, etc.)
  实现 3D 开发技能（网格、光照、动画等）
- Implement additional skills as needed (audio, networking, GDScript, etc.)
  根据需要实现其他技能（音频、网络、GDScript 等）

### Phase 3: Agent-Assisted Development
### 第三阶段：智能体辅助开发
- Integrate RAG knowledge base and skills with local Godot 4.6.2
  将 RAG 知识库和技能与本地 Godot 4.6.2 集成
- Implement agent-assisted development workflow
  实现智能体辅助开发工作流
- Test and validate agent capabilities in real Godot projects
  在真实 Godot 项目中测试和验证智能体能力
- Optimize and iterate based on development feedback
  根据开发反馈进行优化和迭代
