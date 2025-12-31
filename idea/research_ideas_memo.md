# 研究Idea备忘录

**创建时间**: 2025-12-30

---

## Idea 1: SecAgentBench - 安全Agent评估基准

### 核心概念
构建针对中文安全告警研判场景的LLM Agent评估Benchmark

### 研究问题
RQ1: 不同LLM在安全告警研判任务上的表现差异？
RQ2: 哪些类型的告警最容易导致LLM错误？
RQ3: Agent架构设计如何影响研判准确性？

### 数据集设计
- 基于L2 Agent的告警类型分类
- 30-50个精标注测试用例
- Ground Truth由安全专家标注
- 包含正例(真实攻击)和负例(误报/业务行为)

### 评估指标
- 研判准确率 (Accuracy)
- 各类别F1-Score
- 幻觉率 (Hallucination Rate)
- 一致性 (Consistency across runs)

### 差异化优势
- 中文安全场景(现有Benchmark多为英文)
- 真实多Agent系统评估
- 关注研判质量而非单纯检测

---

## Idea 2: ExplainSOC - 可解释安全研判

### 核心概念
让安全Agent的研判决策可追溯、可审计

### 研究问题
RQ1: 如何生成对安全分析师有意义的解释？
RQ2: 多Agent链如何提供推理追溯？
RQ3: 解释如何影响分析师信任和决策？

### 技术方案
1. Agent输出结构化(Markdown)保留推理过程
2. 关键证据链条提取
3. 置信度评估与不确定性展示

### 基于L2 Agent的实现
- 利用现有Agent链作为解释基础
- 每个Agent输出作为推理步骤
- 综合研判时引用前序Agent结论

---

## Idea 3: HalluGuard - 安全决策幻觉防护

### 核心概念
检测和防止安全Agent产生危险的幻觉输出

### 安全领域幻觉类型
1. 虚构威胁情报(不存在的CVE/攻击组织)
2. 错误的攻击路径推断
3. 虚假的处置建议
4. 误判真实攻击为误报

### 检测方法
1. 多Agent交叉验证
2. 输出与工具返回的一致性检查
3. 研判代码合理性验证
4. 历史baseline对比

### 缓解策略
1. 强制引用证据
2. 低置信度时标记
3. 关键决策人工复核触发

---

## Idea 4: 防御方法对比评估

### 核心概念
系统化对比现有防御方法在安全Agent场景的有效性

### 待评估防御方法
- Spotlighting (区分数据来源)
- CoTA (思维链验证)
- 输入净化
- 提示隔离
- 输出约束

### 评估维度
- 防御有效性 (ASR下降)
- 误拦截率 (False Positive)
- 性能开销 (延迟增加)
- 可部署性

### 基于L2 Agent的优势
在真实系统上评估,比synthetic更有说服力

---

## 竞争对手论文速查表

| 论文 | 关键点 | 与L2的关系 |
|------|--------|-----------|
| Adversarial Hallucination Engineering | SOC RAG投毒, HPC, CoTA | 场景类似,需规避 |
| Agent Session Smuggling | A2A协议攻击 | Multi-Agent相关 |
| Prompt Infection | 自复制注入 | Multi-Agent相关 |
| InjecAgent | 间接注入Benchmark | 评估类竞品 |
| CORTEX | Multi-Agent告警分析 | 架构类似 |
| CyberSecEval | 安全LLM评估 | 评估类竞品 |

---

## 快速产出路径

**推荐路径**: Idea 1 (SecAgentBench)

**理由**:
1. 工作量可控
2. Benchmark论文认可度高
3. 中文场景有稀缺性
4. L2 Agent直接可用

**4周计划**:
- Week 1: 数据集设计与标注
- Week 2: 多LLM测试
- Week 3: 结果分析与消融实验
- Week 4: 论文撰写

---

*备注: 以上Idea均需进一步文献调研确认未被覆盖*
