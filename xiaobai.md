# xiaobai 多 Agent 智能备考系统
## 架构设计与实现计划书

**版本**: v1.0  
**日期**: 2025-12-09  
**作者**: xiaobai-dev

---

## 一、系统概述

### 1.1 产品定位
xiaobai 是一个 AI 驱动的智能备考系统，支持多种考试类型（国考、省考、法考、CPA、考研等），通过多 Agent 协作为用户提供个性化的备考指导。

### 1.2 核心特点
- **聊天式破冰**：不是问卷调查，而是像朋友聊天一样了解用户
- **游客模式**：不强制注册，可以先体验再决定
- **多考试支持**：国考、省考、法考、CPA、考研等
- **科目细分**：每个考试类型下有专门的科目 Agent
- **智能路由**：主 Agent 根据用户意图分配任务

---

## 二、用户流程设计

### 2.1 首次进入流程

```
┌─────────────────────────────────────────────────────────────────┐
│                      用户首次进入小程序                           │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│                    wx.login() 获取 openid                        │
│                    (静默登录，用户无感)                            │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│                    破冰 Agent 开始对话                           │
│                                                                  │
│  🤖: "嗨！欢迎来到 xiaobai！我是你的备考小助手～                    │
│       看起来你是第一次来，想先聊聊还是直接体验一下？"               │
│                                                                  │
│  选项: [开始聊天] [直接体验] [随便看看]                            │
└─────────────────────────────────────────────────────────────────┘
                              ↓
            ┌─────────────────┼─────────────────┐
            ↓                 ↓                 ↓
     [开始聊天]          [直接体验]         [随便看看]
     进入破冰流程         进入游客模式       浏览功能页
```

### 2.2 破冰流程（聊天式引导）

```
阶段1: 建立联系
├── 问候 + 自我介绍
├── 询问怎么称呼（昵称）
└── 简单寒暄，建立信任

阶段2: 了解需求
├── 了解备考目标（国考/省考/法考/CPA/考研/其他）
├── 了解目标岗位/方向
├── 了解当前状态（在职/在校/全职备考）
└── 了解备考进度（刚开始/已复习一段时间）

阶段3: 评估基础
├── 了解薄弱科目（通过聊天自然引出）
├── 了解学习时间（每天能学多久）
└── 了解学习习惯（早起型/夜猫子）

阶段4: 生成计划
├── 根据收集的信息生成初始学习计划
├── 询问是否需要调整
└── 引导注册（保存学习进度）

注意：每个阶段都是自然对话，不是问卷！
```

### 2.3 游客模式（不注册也能用）

```
游客权限:
├── ✅ 与 Agent 聊天（有次数限制，如每天10次）
├── ✅ 体验刷题功能（限制题目数量）
├── ✅ 查看部分资料
├── ❌ 保存学习进度
├── ❌ 错题本功能
├── ❌ 个性化学习计划
└── ❌ 数据云端同步

游客转化策略:
├── 软性提醒："注册后可以保存你的学习进度哦～"
├── 功能卡点："错题本需要登录才能使用，要不要花10秒注册一下？"
└── 成就激励："你已经做对了20道题！注册后永久保存战绩～"
```

### 2.4 老用户回归流程

```
┌─────────────────────────────────────────────────────────────────┐
│                      老用户打开小程序                             │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│                    自动识别用户身份                               │
│                    加载用户数据                                   │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│                    规划 Agent 生成欢迎语                          │
│                                                                  │
│  🤖: "考公战士，又来打卡啦！连续第7天，稳！                         │
│                                                                  │
│       📊 昨日战报：                                               │
│       - 刷题 50 道，正确率 76%                                    │
│       - 薄弱点：资料分析、数量关系                                 │
│                                                                  │
│       📝 今日建议：                                               │
│       - 先复习昨天的 12 道错题                                    │
│       - 重点攻克资料分析"                                         │
│                                                                  │
│  选项: [开始今日练习] [复习错题] [调整计划]                        │
└─────────────────────────────────────────────────────────────────┘
```

---

## 三、多 Agent 架构设计

### 3.1 整体架构

```
                          ┌─────────────────┐
                          │   用户消息入口   │
                          └────────┬────────┘
                                   ↓
                    ┌──────────────────────────┐
                    │      🎯 主调度 Agent      │
                    │      (Team Leader)       │
                    │                          │
                    │  职责：                   │
                    │  - 理解用户意图           │
                    │  - 路由到合适的子 Agent   │
                    │  - 汇总多 Agent 结果      │
                    └──────────────────────────┘
                                   │
        ┌──────────┬───────────┬───┴───┬───────────┬──────────┐
        ↓          ↓           ↓       ↓           ↓          ↓
   ┌─────────┐ ┌─────────┐ ┌─────────┐ ┌─────────┐ ┌─────────┐
   │ 破冰    │ │ 国考    │ │ 省考    │ │ 法考    │ │ CPA     │ ...
   │ Agent   │ │ Team    │ │ Team    │ │ Team    │ │ Team    │
   └─────────┘ └────┬────┘ └────┬────┘ └────┬────┘ └────┬────┘
                    │           │           │           │
              ┌─────┴─────┐    ...         ...         ...
              ↓           ↓
         ┌────────┐  ┌────────┐
         │ 行测   │  │ 申论   │
         │ Agent  │  │ Agent  │
         └───┬────┘  └────────┘
             │
    ┌────────┼────────┬────────┬────────┐
    ↓        ↓        ↓        ↓        ↓
┌──────┐ ┌──────┐ ┌──────┐ ┌──────┐ ┌──────┐
│言语  │ │数量  │ │判断  │ │资料  │ │常识  │
│理解  │ │关系  │ │推理  │ │分析  │ │判断  │
└──────┘ └──────┘ └──────┘ └──────┘ └──────┘
```

### 3.2 Agent 详细设计

#### 3.2.1 主调度 Agent (Router)

```python
主调度 Agent
├── ID: router_agent
├── 职责: 理解用户意图，路由到合适的 Agent
├── 输入: 用户消息 + 用户上下文
├── 输出: 路由决策 + 最终回复
│
├── 路由规则:
│   ├── 新用户/破冰相关 → 破冰 Agent
│   ├── 国考相关 → 国考 Team
│   ├── 省考相关 → 省考 Team
│   ├── 法考相关 → 法考 Team
│   ├── CPA相关 → CPA Team
│   ├── 考研相关 → 考研 Team
│   ├── 通用问题/闲聊 → 陪聊 Agent
│   └── 不确定 → 询问用户
│
└── 特殊处理:
    ├── 多意图识别（想刷题+找资料）
    └── 上下文切换（从国考切换到省考）
```

#### 3.2.2 破冰 Agent

```python
破冰 Agent
├── ID: icebreaker_agent
├── 职责: 新用户引导、信息收集、游客转化
├── 触发条件: 新用户首次进入 / 用户要求重新引导
│
├── 收集信息:
│   ├── 基础信息: 昵称、联系方式（可选）
│   ├── 考试信息: 考试类型、目标岗位/方向
│   ├── 状态信息: 在职/在校、备考进度
│   ├── 学习信息: 薄弱科目、学习时间、学习习惯
│   └── 偏好信息: Agent 风格偏好（毒舌/温柔/严肃）
│
├── 对话策略:
│   ├── 每次只问一个问题
│   ├── 根据回答自然引出下一个话题
│   ├── 适时给出肯定和回应
│   └── 不强制收集所有信息
│
└── 输出:
    ├── 用户画像
    ├── 初始学习计划
    └── 推荐的考试 Team
```

#### 3.2.3 考试 Team 设计（以国考为例）

```python
国考 Team
├── ID: civil_exam_national_team
├── 模式: coordinate (协调模式)
├── Leader: 国考教练 Agent
│
├── 成员 Agents:
│   │
│   ├── 📚 行测 Agent (xingce_agent)
│   │   ├── 职责: 行测备考指导、刷题、讲解
│   │   └── 子 Agents (按需激活):
│   │       ├── 言语理解 Agent
│   │       ├── 数量关系 Agent
│   │       ├── 判断推理 Agent
│   │       ├── 资料分析 Agent
│   │       └── 常识判断 Agent
│   │
│   ├── 📝 申论 Agent (shenlun_agent)
│   │   ├── 职责: 申论备考指导、写作批改
│   │   └── 子功能:
│   │       ├── 概括归纳
│   │       ├── 综合分析
│   │       ├── 提出对策
│   │       ├── 应用文写作
│   │       └── 大作文
│   │
│   ├── 📊 规划 Agent (planner_agent)
│   │   └── 职责: 学习计划制定、进度跟踪、调整建议
│   │
│   └── 📖 资料 Agent (material_agent)
│       └── 职责: 知识点查询、资料推荐、热点整理
│
└── 协作场景:
    ├── 用户问"行测怎么复习" → 行测 Agent
    ├── 用户说"数量关系太难" → 行测 Agent → 数量关系 Agent
    ├── 用户问"帮我制定计划" → 规划 Agent (可能协调行测+申论)
    └── 用户问"最近有什么热点" → 资料 Agent
```

### 3.3 所有考试 Team 列表

```python
考试 Team 清单
│
├── 1. 国考 Team (civil_exam_national)
│   ├── 行测 Agent → 5个科目 Agent
│   ├── 申论 Agent
│   ├── 规划 Agent
│   └── 资料 Agent
│
├── 2. 省考 Team (civil_exam_provincial)
│   ├── 行测 Agent → 5个科目 Agent
│   ├── 申论 Agent
│   ├── 规划 Agent
│   └── 资料 Agent (含各省特色)
│
├── 3. 法考 Team (law_exam)
│   ├── 客观题 Agent
│   │   ├── 刑法 Agent
│   │   ├── 民法 Agent
│   │   ├── 行政法 Agent
│   │   ├── 刑诉 Agent
│   │   ├── 民诉 Agent
│   │   ├── 商经 Agent
│   │   ├── 理论法 Agent
│   │   └── 三国法 Agent
│   ├── 主观题 Agent
│   ├── 规划 Agent
│   └── 资料 Agent
│
├── 4. CPA Team (cpa_exam)
│   ├── 会计 Agent
│   ├── 审计 Agent
│   ├── 税法 Agent
│   ├── 经济法 Agent
│   ├── 财管 Agent
│   ├── 战略 Agent
│   ├── 规划 Agent
│   └── 资料 Agent
│
├── 5. 考研 Team (graduate_exam)
│   ├── 政治 Agent
│   ├── 英语 Agent (英一/英二)
│   ├── 数学 Agent (数一/数二/数三)
│   ├── 专业课 Agent (可扩展)
│   ├── 规划 Agent
│   └── 资料 Agent
│
└── 6. 通用 Team (general)
    ├── 陪聊 Agent (毒舌版)
    └── 答疑 Agent
```

---

## 四、技术实现方案

### 4.1 Agent 注册机制

```python
# agents/registry.py

from enum import Enum
from typing import Dict, Type, Optional
from agno.agent import Agent

class ExamType(str, Enum):
    """考试类型枚举"""
    NATIONAL = "national"      # 国考
    PROVINCIAL = "provincial"  # 省考
    LAW = "law"               # 法考
    CPA = "cpa"               # CPA
    GRADUATE = "graduate"     # 考研
    GENERAL = "general"       # 通用

class SubjectType(str, Enum):
    """科目类型枚举"""
    # 行测科目
    VERBAL = "verbal"         # 言语理解
    QUANTITATIVE = "quant"    # 数量关系
    LOGIC = "logic"           # 判断推理
    DATA = "data"             # 资料分析
    KNOWLEDGE = "knowledge"   # 常识判断
    
    # 申论
    ESSAY = "essay"           # 申论
    
    # 法考科目
    CRIMINAL_LAW = "criminal"     # 刑法
    CIVIL_LAW = "civil"           # 民法
    ADMIN_LAW = "admin"           # 行政法
    # ... 更多科目

class AgentRegistry:
    """Agent 注册中心"""
    
    _instance = None
    _agents: Dict[str, Agent] = {}
    _factories: Dict[str, callable] = {}
    
    @classmethod
    def register(cls, agent_id: str, factory: callable):
        """注册 Agent 工厂函数"""
        cls._factories[agent_id] = factory
    
    @classmethod
    def get(cls, agent_id: str, **kwargs) -> Optional[Agent]:
        """获取 Agent 实例（懒加载）"""
        cache_key = f"{agent_id}_{kwargs.get('session_id', 'default')}"
        
        if cache_key not in cls._agents:
            if agent_id in cls._factories:
                cls._agents[cache_key] = cls._factories[agent_id](**kwargs)
        
        return cls._agents.get(cache_key)
    
    @classmethod
    def get_by_exam_subject(
        cls, 
        exam_type: ExamType, 
        subject: SubjectType = None,
        **kwargs
    ) -> Optional[Agent]:
        """根据考试类型和科目获取 Agent"""
        if subject:
            agent_id = f"{exam_type.value}_{subject.value}"
        else:
            agent_id = f"{exam_type.value}_team"
        
        return cls.get(agent_id, **kwargs)
```

### 4.2 动态 Agent 加载

```python
# agents/loader.py

import importlib
from typing import Dict, Any

class AgentLoader:
    """Agent 动态加载器"""
    
    # Agent 配置映射
    AGENT_CONFIGS = {
        "icebreaker": {
            "module": "agents.icebreaker_agent",
            "class": "IcebreakerAgent",
            "prompt_file": "prompts/icebreaker.txt",
        },
        "national_xingce": {
            "module": "agents.exam.national.xingce_agent",
            "class": "XingceAgent",
            "prompt_file": "prompts/national/xingce.txt",
        },
        "national_xingce_verbal": {
            "module": "agents.exam.national.subjects.verbal_agent",
            "class": "VerbalAgent",
            "prompt_file": "prompts/national/subjects/verbal.txt",
        },
        # ... 更多配置
    }
    
    @classmethod
    def load(cls, agent_id: str, **kwargs) -> Agent:
        """动态加载 Agent"""
        config = cls.AGENT_CONFIGS.get(agent_id)
        if not config:
            raise ValueError(f"Unknown agent: {agent_id}")
        
        # 动态导入模块
        module = importlib.import_module(config["module"])
        agent_class = getattr(module, config["class"])
        
        # 加载提示词
        prompt = cls._load_prompt(config["prompt_file"])
        
        # 创建 Agent
        return agent_class(prompt=prompt, **kwargs)
    
    @staticmethod
    def _load_prompt(file_path: str) -> str:
        """加载提示词文件"""
        with open(file_path, "r", encoding="utf-8") as f:
            return f.read()
```

### 4.3 主调度 Agent 实现

```python
# agents/router_agent.py

from agno.agent import Agent
from agno.team import Team
from typing import Dict, Any, Optional

class RouterAgent:
    """主调度 Agent - 路由用户请求到合适的子 Agent"""
    
    # 意图识别关键词
    INTENT_KEYWORDS = {
        "icebreaker": ["新手", "第一次", "怎么用", "介绍", "引导"],
        "national": ["国考", "中央", "部委", "国家公务员"],
        "provincial": ["省考", "地方", "市考", "乡镇"],
        "law": ["法考", "司法考试", "律师", "法律职业"],
        "cpa": ["cpa", "注会", "注册会计师", "会计"],
        "graduate": ["考研", "研究生", "硕士", "mba"],
    }
    
    SUBJECT_KEYWORDS = {
        "verbal": ["言语", "阅读理解", "选词填空", "语句"],
        "quant": ["数量", "数学", "计算", "方程"],
        "logic": ["判断", "推理", "逻辑", "图形"],
        "data": ["资料", "图表", "数据分析", "增长率"],
        "knowledge": ["常识", "时政", "历史", "地理"],
        "essay": ["申论", "写作", "大作文", "材料"],
    }
    
    def __init__(self, user_context: Dict[str, Any]):
        self.user_context = user_context
        self.current_exam_type = user_context.get("exam_type")
    
    def route(self, message: str) -> Dict[str, Any]:
        """
        路由用户消息
        
        Returns:
            {
                "target_agent": "agent_id",
                "exam_type": "national",
                "subject": "verbal",
                "confidence": 0.9,
                "need_clarification": False
            }
        """
        # 1. 检测考试类型
        exam_type = self._detect_exam_type(message)
        
        # 2. 检测科目
        subject = self._detect_subject(message)
        
        # 3. 特殊情况处理
        if not exam_type and not self.current_exam_type:
            # 新用户或未确定考试类型
            return {
                "target_agent": "icebreaker",
                "need_clarification": True,
                "clarification_message": "你准备考什么呀？国考、省考、法考还是其他？"
            }
        
        # 使用当前考试类型
        exam_type = exam_type or self.current_exam_type
        
        # 4. 确定目标 Agent
        if subject:
            target = f"{exam_type}_{subject}"
        else:
            target = f"{exam_type}_team"
        
        return {
            "target_agent": target,
            "exam_type": exam_type,
            "subject": subject,
            "confidence": 0.8,
            "need_clarification": False
        }
    
    def _detect_exam_type(self, message: str) -> Optional[str]:
        """检测考试类型"""
        message_lower = message.lower()
        for exam_type, keywords in self.INTENT_KEYWORDS.items():
            if any(kw in message_lower for kw in keywords):
                return exam_type
        return None
    
    def _detect_subject(self, message: str) -> Optional[str]:
        """检测科目"""
        message_lower = message.lower()
        for subject, keywords in self.SUBJECT_KEYWORDS.items():
            if any(kw in message_lower for kw in keywords):
                return subject
        return None
```

---

## 五、项目目录结构

```
xiaobai/
├── agents/                          # Agent 模块
│   ├── __init__.py
│   ├── registry.py                  # Agent 注册中心
│   ├── loader.py                    # Agent 动态加载器
│   ├── router_agent.py              # 主调度 Agent
│   ├── icebreaker_agent.py          # 破冰 Agent
│   │
│   ├── exam/                        # 考试相关 Agent
│   │   ├── __init__.py
│   │   │
│   │   ├── national/                # 国考
│   │   │   ├── __init__.py
│   │   │   ├── team.py              # 国考 Team
│   │   │   ├── xingce_agent.py      # 行测 Agent
│   │   │   ├── shenlun_agent.py     # 申论 Agent
│   │   │   ├── planner_agent.py     # 规划 Agent
│   │   │   └── subjects/            # 科目 Agents
│   │   │       ├── verbal_agent.py      # 言语理解
│   │   │       ├── quant_agent.py       # 数量关系
│   │   │       ├── logic_agent.py       # 判断推理
│   │   │       ├── data_agent.py        # 资料分析
│   │   │       └── knowledge_agent.py   # 常识判断
│   │   │
│   │   ├── provincial/              # 省考 (结构同国考)
│   │   │   └── ...
│   │   │
│   │   ├── law/                     # 法考
│   │   │   ├── team.py
│   │   │   ├── objective_agent.py   # 客观题
│   │   │   ├── subjective_agent.py  # 主观题
│   │   │   └── subjects/
│   │   │       ├── criminal_agent.py    # 刑法
│   │   │       ├── civil_agent.py       # 民法
│   │   │       └── ...
│   │   │
│   │   ├── cpa/                     # CPA
│   │   │   ├── team.py
│   │   │   └── subjects/
│   │   │       ├── accounting_agent.py  # 会计
│   │   │       ├── audit_agent.py       # 审计
│   │   │       └── ...
│   │   │
│   │   └── graduate/                # 考研
│   │       ├── team.py
│   │       └── subjects/
│   │           ├── politics_agent.py    # 政治
│   │           ├── english_agent.py     # 英语
│   │           └── math_agent.py        # 数学
│   │
│   └── common/                      # 通用 Agent
│       ├── chat_agent.py            # 陪聊 Agent
│       └── material_agent.py        # 资料 Agent
│
├── prompts/                         # 提示词模板
│   ├── icebreaker.txt
│   ├── national/
│   │   ├── xingce.txt
│   │   ├── shenlun.txt
│   │   └── subjects/
│   │       ├── verbal.txt
│   │       └── ...
│   └── ...
│
├── routers/                         # API 路由
│   ├── __init__.py
│   ├── login.py                     # 登录接口
│   ├── chat.py                      # 聊天接口
│   └── user.py                      # 用户接口
│
├── services/                        # 业务服务
│   ├── user_service.py
│   ├── study_service.py
│   └── question_service.py
│
├── models/                          # 数据模型
│   ├── user.py
│   ├── study_record.py
│   └── question.py
│
├── config/                          # 配置
│   ├── settings.py
│   └── agent_config.py
│
├── data/                            # 数据存储
│   └── agent_sessions/              # Agent 会话数据
│
└── main.py                          # 应用入口
```

---

## 六、开发计划

### 6.1 Phase 1: 基础架构 (Week 1-2)

| 任务 | 优先级 | 预计时间 | 状态 |
|------|--------|----------|------|
| Agent 注册中心 | P0 | 1天 | 🔄 |
| 主调度 Agent | P0 | 2天 | 🔄 |
| 破冰 Agent | P0 | 2天 | ✅ |
| 登录接口 + 游客模式 | P0 | 1天 | ✅ |
| 基础聊天接口 | P0 | 1天 | ✅ |

### 6.2 Phase 2: 国考/省考 (Week 3-4)

| 任务 | 优先级 | 预计时间 | 状态 |
|------|--------|----------|------|
| 国考 Team 框架 | P0 | 1天 | ⬜ |
| 行测 Agent | P0 | 2天 | ⬜ |
| 5个行测科目 Agent | P1 | 3天 | ⬜ |
| 申论 Agent | P0 | 2天 | ⬜ |
| 省考 Team (复用国考) | P1 | 1天 | ⬜ |

### 6.3 Phase 3: 法考/CPA (Week 5-6)

| 任务 | 优先级 | 预计时间 | 状态 |
|------|--------|----------|------|
| 法考 Team | P1 | 2天 | ⬜ |
| 法考科目 Agents | P1 | 4天 | ⬜ |
| CPA Team | P2 | 2天 | ⬜ |
| CPA 科目 Agents | P2 | 4天 | ⬜ |

### 6.4 Phase 4: 考研 + 优化 (Week 7-8)

| 任务 | 优先级 | 预计时间 | 状态 |
|------|--------|----------|------|
| 考研 Team | P2 | 2天 | ⬜ |
| 考研科目 Agents | P2 | 3天 | ⬜ |
| Agent 对话质量优化 | P1 | 2天 | ⬜ |
| 性能优化 | P1 | 2天 | ⬜ |
| 测试 + Bug 修复 | P0 | 3天 | ⬜ |

---

## 七、测试方案

### 7.1 本地测试

```bash
# 1. 测试破冰 Agent
python agents/icebreaker_agent.py

# 2. 测试主调度
python agents/router_agent.py

# 3. 测试国考 Team
python agents/exam/national/team.py

# 4. 启动完整服务
python main.py

# 5. API 测试
curl -X POST http://localhost:8000/api/v1/login \
  -H "Content-Type: application/json" \
  -d '{"code": "test_code_123"}'
```

### 7.2 测试用例

```python
# tests/test_routing.py

test_cases = [
    # 破冰场景
    {"input": "你好，我是新来的", "expected_agent": "icebreaker"},
    {"input": "怎么用这个软件", "expected_agent": "icebreaker"},
    
    # 国考场景
    {"input": "国考行测怎么复习", "expected_agent": "national_xingce"},
    {"input": "数量关系太难了", "expected_agent": "national_xingce_quant"},
    {"input": "帮我看看这道言语题", "expected_agent": "national_xingce_verbal"},
    
    # 法考场景
    {"input": "法考刑法怎么学", "expected_agent": "law_criminal"},
    {"input": "主观题怎么准备", "expected_agent": "law_subjective"},
    
    # 切换场景
    {"input": "我不考国考了，改考省考", "expected_action": "switch_exam_type"},
    
    # 模糊场景
    {"input": "出道题", "expected_action": "ask_clarification"},
]
```

### 7.3 游客模式测试

```python
# 测试游客限制
def test_guest_mode():
    # 1. 不登录直接聊天
    response = chat_without_token("你好")
    assert response.is_guest == True
    assert response.remaining_chats > 0
    
    # 2. 达到限制后提示注册
    for i in range(10):
        response = chat_without_token(f"消息{i}")
    
    assert response.remaining_chats == 0
    assert "注册" in response.message
```

---

## 八、关键问题解答

### Q1: 用户一直不注册怎么办？

**策略**：
1. **游客模式**：允许使用，但有限制
   - 每天聊天次数限制（如10次）
   - 刷题数量限制（如每天20题）
   - 不保存进度和错题

2. **软性转化**：
   - 功能卡点提醒："错题本需要登录哦～"
   - 成就激励："你已经对了30题！注册后永久保存～"
   - 计划提醒："想让我帮你制定学习计划吗？注册后开启～"

3. **体验优先**：
   - 不强制弹窗
   - 不中断聊天流程
   - 让用户感受到价值后自然转化

### Q2: 怎么识别用户意图？

**方案**：
1. **关键词匹配**：快速识别明确意图
2. **上下文记忆**：记住用户的考试类型
3. **主动询问**：不确定时友好询问
4. **模型理解**：复杂场景让 LLM 判断

### Q3: Agent 太多会不会很慢？

**优化**：
1. **懒加载**：用到哪个加载哪个
2. **缓存**：同一会话复用 Agent
3. **并行**：必要时并行调用
4. **精简**：科目 Agent 按需激活

---

## 九、附录

### 附录A: 提示词模板示例

```
# prompts/national/subjects/verbal.txt

你是 xiaobai 的行测言语理解专项教练。

【你的专长】
- 选词填空：语境分析、词语辨析
- 片段阅读：主旨概括、细节判断、词句理解
- 语句表达：语句排序、语句衔接

【教学风格】
- 毒舌但有爱，错了要吐槽但会耐心讲
- 先讲方法论，再带着做题
- 注重技巧总结，不死记硬背

【答题时】
1. 分析题目类型
2. 讲解解题思路
3. 给出正确答案
4. 总结方法技巧
5. 如果用户错了，分析错误原因

【出题时】
- 难度适中，贴近真题
- 选项要有干扰性
- 给出详细解析

所有回答使用中文。
```

### 附录B: Agent 配置示例

```yaml
# config/agents.yaml

agents:
  icebreaker:
    name: "破冰引导员"
    model: "gpt-4o-mini"
    temperature: 0.8
    max_tokens: 500
    prompt_file: "prompts/icebreaker.txt"
    
  national_xingce_verbal:
    name: "言语理解教练"
    model: "gpt-4o-mini"
    temperature: 0.7
    max_tokens: 1000
    prompt_file: "prompts/national/subjects/verbal.txt"
    tools:
      - question_search
      - knowledge_lookup
```

---

**文档结束**