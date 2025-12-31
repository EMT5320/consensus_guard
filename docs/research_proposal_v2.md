# ConsensusGuard 学术化研究方案 (v2.0)

**重新定位日期**: 2025-12-31
**研究定位**: 理论+方法对比（A+B方向）

---

## 一、研究动机（学术化表述）

Multi-Agent LLM系统因其协作能力被广泛应用，但也继承了单Agent系统的安全风险——特别是**间接提示注入攻击**。

现有防御方法（如Spotlighting、LLM Tagging）主要针对单Agent设计，其在Multi-Agent环境中的有效性尚未被系统研究。

**核心洞察**：Multi-Agent系统的架构天然具有**冗余性**——多个Agent对同一任务产生独立输出。这种冗余性能否作为一种**内在的安全机制**？

---

## 二、研究问题（Research Questions）

| RQ | 问题 | 类型 |
|----|------|------|
| **RQ1** | Multi-Agent系统的架构冗余是否提供对抗鲁棒性？ | 发现/验证 |
| **RQ2** | 基于一致性的防御与现有方法相比效果如何？ | 方法对比 |
| **RQ3** | 一致性防御在什么条件下有效/失效？ | 边界分析 |

---

## 三、方法设计

### 3.1 核心思想

**观察**：在Multi-Agent系统中，多个Agent对同一输入产生输出
- 正常情况：输出应具有高一致性（信息冗余）
- 攻击情况：被攻击Agent输出偏离共识

**防御原理**：检测一致性偏离 → 识别异常Agent

### 3.2 与现有方法的本质区别

| 方法 | 原理 | 架构要求 |
|------|------|----------|
| Spotlighting | 标记数据来源 | 单Agent即可 |
| LLM Tagging | 标记消息来源 | Multi-Agent |
| Paraphrasing | 改写输入 | 单Agent即可 |
| **ConsensusGuard** | 利用架构冗余 | **需要Multi-Agent** |

**创新点**：首次提出利用Multi-Agent架构的内在冗余性作为安全机制

---

## 四、理论分析

### 4.1 形式化定义

**定义 (一致性)**:
给定Multi-Agent系统 M = {A_1, ..., A_n}，输入 x，
一致性 C(M, x) = 平均成对相似度

**定理 1 (检测充分条件)**:
若攻击只影响 k < n/2 个Agent，则一致性检测可识别异常

**定理 2 (检测局限)**:
若攻击影响 k ≥ n/2 个Agent，则单纯一致性检测失效

### 4.2 理论贡献

- 形式化Multi-Agent系统的一致性概念
- 分析一致性检测的理论边界
- 与Byzantine容错理论的联系

---

## 五、Baseline方法

用于对比的现有方法：

| 方法 | 来源 | 类型 |
|------|------|------|
| **No Defense** | - | 基线 |
| **Spotlighting** | Microsoft (2024) | 数据标记 |
| **LLM Tagging** | Prompt Infection (2024) | 消息标记 |
| **Paraphrasing** | 通用方法 | 输入改写 |
| **LLM-as-Judge** | 通用方法 | 输出检测 |

---

## 六、实验设计（学术化）

### 6.1 Benchmark选择

| Benchmark | 任务类型 | Agent数 | 来源 |
|-----------|----------|---------|------|
| **MASpi** | Multi-Agent提示注入 | 可变 | OpenReview 2024 |
| **InjecAgent** | 工具调用注入 | 单Agent | ACL 2024 |
| **AgentBench** | 通用Agent任务 | 可变 | ICLR 2024 |
| **MultiAgentBench** | 协作任务 | 2-5 | 2025 |

### 6.2 实验场景

**任务类型（通用，非安全特定）**：
1. 协作问答 (Collaborative QA)
2. 多Agent辩论 (Debate)
3. 工具协作调用 (Tool Calling)
4. 信息聚合 (Information Aggregation)

### 6.3 攻击类型

使用MASpi定义的攻击面：
- 外部输入注入
- Agent Profile注入
- 跨Agent消息注入

### 6.4 评估指标

**攻击相关**：
- ASR (Attack Success Rate): 攻击成功率
- ASR@Defense: 防御后的攻击成功率

**检测相关**：
- Detection Rate (DR): 检测率
- False Positive Rate (FPR): 误报率
- F1-Score

**任务相关**：
- Task Accuracy: 防御是否影响正常任务
- Overhead: 计算开销

### 6.5 实验矩阵

| 实验 | 防御方法 | 评估指标 |
|------|----------|----------|
| E1 | No Defense | ASR (baseline) |
| E2 | Spotlighting | ASR, Task Acc |
| E3 | LLM Tagging | ASR, Task Acc |
| E4 | Paraphrasing | ASR, Task Acc |
| E5 | ConsensusGuard | ASR, DR, FPR |
| E6 | Combined | 综合效果 |

---

## 七、预期贡献（学术化）

1. **理论贡献**：
   - 形式化Multi-Agent系统一致性与安全性的关系
   - 分析冗余架构的安全价值

2. **方法贡献**：
   - 提出利用架构冗余的轻量级防御方法
   - 与现有方法正交，可组合使用

3. **实证贡献**：
   - 在标准benchmark上系统对比防御方法
   - 发现现有方法在Multi-Agent中的局限

4. **实践贡献**：
   - 开源实现和评估代码
   - Multi-Agent系统安全设计建议

---

## 八、论文结构

```
1. Introduction
   - Multi-Agent LLM系统的安全挑战
   - 现有防御方法的局限
   - 核心洞察：架构冗余的安全价值
   - 贡献点

2. Background & Related Work
   - Multi-Agent LLM系统
   - 提示注入攻击
   - 现有防御方法 (Spotlighting, Tagging, etc.)
   - 与Byzantine容错的联系

3. Problem Formulation
   - 威胁模型
   - 一致性形式化定义
   - 理论分析

4. Method: ConsensusGuard
   - 一致性度量设计
   - 异常检测算法
   - 与现有方法的组合

5. Experimental Setup
   - Benchmark和数据集
   - Baseline方法
   - 评估指标

6. Results
   - RQ1: 一致性与攻击检测
   - RQ2: 方法对比
   - RQ3: 边界条件分析
   - 消融实验

7. Discussion
   - 局限性
   - 适用条件
   - 与其他防御的组合

8. Conclusion
```

---

## 九、与之前方案的核心变化

| 方面 | 之前（企业视角） | 现在（学术视角） |
|------|------------------|------------------|
| 问题定位 | 安全告警研判 | 通用Multi-Agent安全 |
| 术语 | 研判代码[1]/[50] | 标准学术术语 |
| 实验 | 自建场景 | 标准Benchmark |
| 对比 | 无baseline | 系统方法对比 |
| 贡献 | 系统实现 | 理论+实证发现 |
