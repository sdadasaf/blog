# EPhone AI 接入指南 (Internal)

> **版本:** v2.0 | **更新日期:** 2025-05-20  
> **协议标准:** OpenAI Compatible (用于对话) + Custom REST (用于账户管理)

## 1. 简介
本文档描述了如何接入 EPhone AI 中台。该平台聚合了多个前沿大模型（Grok 4, Claude 4.5, Gemini 3 等），并通过统一的 OpenAI 兼容接口对外提供服务。

---

## 2. 核心配置 (Configuration)

请在项目根目录的 `.env` 文件中配置以下环境变量。

> ⚠️ **注意:** 请勿将包含真实 Key 的文件提交到 Git 仓库。

```dotenv
# ==============================
# 1. LLM 对话服务配置 (OpenAI 协议)
# ==============================
# 默认服务提供商标记
AI_DEFAULT_PROVIDER=ephone

# 接口地址 (Base URL)
EPHONE_BASE_URL=[https://api.ephone.chat/v1](https://api.ephone.chat/v1)

# 鉴权密钥 (API Key)
EPHONE_API_KEY=sk-vakH4awfFSF4BrS8c8Ujqc0zqDKI7GdGUYcj2P973GKx9nv2

# ==============================
# 2. 系统管理配置 (余额/账户查询)
# ==============================
# 用户唯一标识
EPHONE_USER_ID=13803

# 系统级管理令牌 (用于高权限操作)
EPHONE_SYSTEM_TOKEN=x64S1XsMhzAE4HjtSGF3dbF5JxTgeSRg

模型名称 (Model Name),类型/推测特点,推荐场景
grok-4-1-fast-non-reasoning,极速版,高并发、低延迟要求的简单对话或分类任务
claude-opus-4-5-20251101,超强推理版,复杂逻辑分析、长文本写作、代码生成 (主力模型)
gemini-3-pro-image-preview,多模态版,需要图像理解或超长上下文的场景
gemini-3-pro-preview,通用增强版,平衡速度与智力的通用任务
qwen3-max-preview,中文增强版,对中文语义理解要求极高的场景
nano-banana-2,轻量版,边缘计算或极低成本的简单任务