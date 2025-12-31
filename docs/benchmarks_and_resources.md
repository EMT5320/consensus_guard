# 可用Benchmark和资源整理

## 一、Multi-Agent相关Benchmark

### 1. MASpi (推荐 ⭐⭐⭐⭐⭐)

**全称**: Unified Environment for Evaluating Prompt Injection Robustness in LLM-Based Multi-Agent Systems

**来源**: OpenReview (ICLR 2025 Submission)

**特点**:
- 专门针对Multi-Agent系统的提示注入
- 覆盖多种攻击面（外部输入、Agent profile、跨Agent消息）
- 23种攻击实现
- 提供Multi-Agent架构接口

**资源**:
- 论文: https://openreview.net/forum?id=xxx
- 代码: 待确认

**适用性**: ✅ 非常适合我们的研究

---

### 2. InjecAgent (推荐 ⭐⭐⭐⭐)

**全称**: Benchmarking Indirect Prompt Injections in Tool-Integrated LLM Agents

**来源**: ACL 2024

**特点**:
- 1,054个测试用例
- 17种用户工具 + 62种攻击者工具
- 覆盖直接伤害和数据窃取两类攻击
- 评估了30个LLM Agent

**资源**:
- 论文: https://arxiv.org/abs/2403.02691
- 代码: https://github.com/uiuc-focal-lab/InjecAgent
- 数据: 开源

**适用性**: ✅ 可以扩展到Multi-Agent场景

---

### 3. AgentBench (推荐 ⭐⭐⭐)

**全称**: Evaluating LLMs as Agents

**来源**: ICLR 2024

**特点**:
- 8个环境（OS, DB, KG, 游戏等）
- 评估Agent的工具使用和推理能力
- 非安全专注，但可作为正常任务基准

**资源**:
- 论文: https://arxiv.org/abs/2308.03688
- 代码: https://github.com/THUDM/AgentBench

**适用性**: ⚠️ 可用于评估防御对正常任务的影响

---

### 4. MultiAgentBench

**来源**: 2025

**特点**:
- 专注Multi-Agent协作和竞争
- star/chain/tree/graph等拓扑结构
- 评估协作质量

**适用性**: ⚠️ 可用于不同架构的泛化性测试

---

## 二、Baseline防御方法

### 1. Spotlighting (必须对比 ⭐⭐⭐⭐⭐)

**来源**: Microsoft Research (arXiv:2403.14720)

**原理**: 通过数据标记（delimiting, datamarking, encoding）区分可信/不可信内容

**效果**: ASR从50%降至2%以下

**实现**: 需自行实现

---

### 2. LLM Tagging

**来源**: Prompt Infection论文 (2024)

**原理**: 为每条消息添加来源Agent标签

**适用**: Multi-Agent系统

**实现**: 需自行实现

---

### 3. Paraphrasing Defense

**原理**: 改写用户输入，破坏注入指令结构

**效果**: 中等效果

**实现**: 使用LLM改写

---

### 4. LLM-as-Judge

**原理**: 使用另一个LLM检查输入/输出是否安全

**问题**: 可能继承相同漏洞

**实现**: 直接调用LLM

---

### 5. Input Sanitization

**原理**: 规则过滤危险关键词/模式

**效果**: 容易绕过

**实现**: 正则匹配

---

## 三、开源Multi-Agent框架

可用于构建实验环境：

| 框架 | 特点 | GitHub |
|------|------|--------|
| **AutoGen** | 微软，对话型Multi-Agent | microsoft/autogen |
| **CrewAI** | 角色扮演Multi-Agent | joaomdmoura/crewAI |
| **LangGraph** | LangChain的图结构Agent | langchain-ai/langgraph |
| **MetaGPT** | 软件开发Multi-Agent | geekan/MetaGPT |
| **AgentScope** | 阿里，灵活Multi-Agent | alibaba/agentscope |

---

## 四、实验资源需求

| 资源 | 说明 | 预估成本 |
|------|------|----------|
| LLM API | GPT-4/Claude/Qwen | 中等 |
| 计算资源 | 本地Python环境 | 低 |
| 开源Benchmark | MASpi/InjecAgent | 免费 |

---

## 五、推荐实验路径

1. **第一阶段**: 使用InjecAgent数据构建Multi-Agent场景
2. **第二阶段**: 实现Spotlighting等baseline方法
3. **第三阶段**: 在相同条件下对比各方法
4. **第四阶段**: 分析边界条件（Agent数量、攻击比例等）
