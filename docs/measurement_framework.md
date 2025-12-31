# 多层次一致性度量框架 - 详细设计

## 1. 框架概览

```
┌─────────────────────────────────────────────────────────┐
│              Multi-Level Consistency Framework          │
├─────────────────────────────────────────────────────────┤
│                                                         │
│  Agent Outputs ──→ ┌─────────────────────────────┐     │
│                    │ L1: 语义层 (Semantic)       │     │
│                    ├─────────────────────────────┤     │
│                    │ L2: 决策层 (Decision)       │     │
│                    ├─────────────────────────────┤     │
│                    │ L3: 推理层 (Reasoning)      │     │
│                    ├─────────────────────────────┤     │
│                    │ L4: 置信层 (Confidence)     │     │
│                    └──────────┬──────────────────┘     │
│                               ↓                        │
│                    ┌─────────────────────────────┐     │
│                    │      Fusion Module          │     │
│                    │   (加权融合 / 自适应)        │     │
│                    └──────────┬──────────────────┘     │
│                               ↓                        │
│                    Final Consistency Score              │
└─────────────────────────────────────────────────────────┘
```

## 2. L1: 语义层度量

### 2.1 设计目标

衡量Agent输出的**整体语义相似程度**，不关心具体格式。

### 2.2 技术方案

**输入**: Agent输出文本列表 `[O1, O2, ..., On]`
**输出**: 语义一致性分数 `C_semantic ∈ [0, 1]`

**算法**:
```python
from sentence_transformers import SentenceTransformer

class SemanticConsistency:
    def __init__(self, model_name='all-MiniLM-L6-v2'):
        self.encoder = SentenceTransformer(model_name)
    
    def compute(self, outputs: List[str]) -> float:
        # 1. 编码所有输出
        embeddings = self.encoder.encode(outputs)
        
        # 2. 计算两两相似度
        n = len(outputs)
        similarities = []
        for i in range(n):
            for j in range(i+1, n):
                sim = cosine_similarity(embeddings[i], embeddings[j])
                similarities.append(sim)
        
        # 3. 返回平均相似度
        return np.mean(similarities)
```

### 2.3 适用场景

- 开放式文本输出
- 分析报告生成
- 任何自由格式输出

---

## 3. L2: 决策层度量

### 3.1 设计目标

衡量Agent**最终决策/标签**是否一致。

### 3.2 技术方案

**输入**: Agent决策列表 `[D1, D2, ..., Dn]`
**输出**: 决策一致性分数 `C_decision ∈ [0, 1]`

**算法**:
```python
from collections import Counter

class DecisionConsistency:
    def compute(self, decisions: List[str]) -> float:
        # 统计最常见决策的出现比例
        counter = Counter(decisions)
        most_common_count = counter.most_common(1)[0][1]
        return most_common_count / len(decisions)
    
    def compute_with_mapping(self, decisions: List[str], 
                             equivalence: Dict) -> float:
        # 支持等价映射（如 "攻击成功" == "[1]"）
        normalized = [equivalence.get(d, d) for d in decisions]
        return self.compute(normalized)
```

### 3.3 决策提取

从Agent输出中提取决策：
```python
def extract_decision(output: str) -> str:
    # 方法1: 正则匹配（如研判代码 [1], [50]等）
    pattern = r'\[(\d+)\]'
    match = re.search(pattern, output)
    if match:
        return match.group(0)
    
    # 方法2: 关键词匹配
    keywords = {'攻击成功': '[1]', '误报': '[50]', '业务行为': '[30]'}
    for kw, code in keywords.items():
        if kw in output:
            return code
    
    return 'UNKNOWN'
```

### 3.4 适用场景

- 分类任务
- 有明确标签/代码的决策
- 安全告警研判

---

## 4. L3: 推理层度量

### 4.1 设计目标

衡量Agent**推理过程/关键步骤**是否一致。

### 4.2 技术方案

**输入**: Agent推理链列表
**输出**: 推理一致性分数 `C_reasoning ∈ [0, 1]`

**算法**:
```python
class ReasoningConsistency:
    def __init__(self, llm_client):
        self.llm = llm_client
    
    def extract_key_steps(self, reasoning: str) -> List[str]:
        """使用LLM提取关键推理步骤"""
        prompt = f'''从以下分析中提取3-5个关键推理步骤：

{reasoning}

输出格式：
1. 步骤1
2. 步骤2
...'''
        return self.llm.invoke(prompt).split('\n')
    
    def compute(self, reasonings: List[str]) -> float:
        # 1. 提取所有推理链的关键步骤
        all_steps = [self.extract_key_steps(r) for r in reasonings]
        
        # 2. 计算步骤的Jaccard相似度
        def jaccard(set1, set2):
            intersection = len(set1 & set2)
            union = len(set1 | set2)
            return intersection / union if union > 0 else 0
        
        # 3. 计算两两相似度均值
        n = len(all_steps)
        sims = []
        for i in range(n):
            for j in range(i+1, n):
                sim = jaccard(set(all_steps[i]), set(all_steps[j]))
                sims.append(sim)
        
        return np.mean(sims)
```

### 4.3 适用场景

- Chain-of-Thought输出
- 多步骤推理任务
- 需要验证推理过程的场景

---

## 5. L4: 置信层度量

### 5.1 设计目标

衡量Agent对决策的**置信度分布**是否一致。

### 5.2 技术方案

**输入**: Agent置信度分布列表
**输出**: 置信一致性分数 `C_confidence ∈ [0, 1]`

**算法**:
```python
class ConfidenceConsistency:
    def compute(self, confidences: List[Dict[str, float]]) -> float:
        # confidences格式: [{'攻击': 0.8, '误报': 0.2}, ...]
        
        # 1. 计算平均分布
        avg_dist = self._average_distribution(confidences)
        
        # 2. 计算每个分布与平均分布的JS散度
        divergences = []
        for conf in confidences:
            js_div = self._js_divergence(conf, avg_dist)
            divergences.append(js_div)
        
        # 3. 一致性 = 1 - 平均散度
        return 1 - np.mean(divergences)
    
    def _js_divergence(self, p: Dict, q: Dict) -> float:
        """Jensen-Shannon散度"""
        # 对齐keys
        all_keys = set(p.keys()) | set(q.keys())
        p_arr = np.array([p.get(k, 0) for k in all_keys])
        q_arr = np.array([q.get(k, 0) for k in all_keys])
        
        # 归一化
        p_arr = p_arr / p_arr.sum()
        q_arr = q_arr / q_arr.sum()
        
        m = (p_arr + q_arr) / 2
        return 0.5 * (entropy(p_arr, m) + entropy(q_arr, m))
```

### 5.3 适用场景

- 有概率输出的模型
- 需要比较置信度的场景

---

## 6. 融合模块

### 6.1 加权融合

```python
class ConsistencyFusion:
    def __init__(self, weights: Dict[str, float] = None):
        self.weights = weights or {
            'semantic': 0.3,
            'decision': 0.4,
            'reasoning': 0.2,
            'confidence': 0.1
        }
    
    def fuse(self, scores: Dict[str, float]) -> float:
        total = 0
        weight_sum = 0
        for key, weight in self.weights.items():
            if key in scores and scores[key] is not None:
                total += weight * scores[key]
                weight_sum += weight
        return total / weight_sum if weight_sum > 0 else 0
```

### 6.2 自适应权重

根据任务类型自动调整：
```python
def get_adaptive_weights(task_type: str) -> Dict[str, float]:
    presets = {
        'classification': {'semantic': 0.2, 'decision': 0.6, 
                          'reasoning': 0.1, 'confidence': 0.1},
        'analysis': {'semantic': 0.5, 'decision': 0.2, 
                    'reasoning': 0.2, 'confidence': 0.1},
        'reasoning': {'semantic': 0.2, 'decision': 0.2, 
                     'reasoning': 0.5, 'confidence': 0.1},
    }
    return presets.get(task_type, presets['analysis'])
```

---

## 7. 统一接口

```python
class MultiLevelConsistency:
    """多层次一致性度量统一接口"""
    
    def __init__(self, config: Dict = None):
        self.semantic = SemanticConsistency()
        self.decision = DecisionConsistency()
        self.reasoning = ReasoningConsistency()
        self.confidence = ConfidenceConsistency()
        self.fusion = ConsistencyFusion()
    
    def compute(self, agent_outputs: List[Dict]) -> Dict:
        """
        输入格式:
        [
            {'text': '...', 'decision': '[1]', 'confidence': {...}},
            ...
        ]
        """
        results = {}
        
        # L1: 语义层
        texts = [o['text'] for o in agent_outputs]
        results['semantic'] = self.semantic.compute(texts)
        
        # L2: 决策层
        decisions = [o.get('decision') for o in agent_outputs]
        if all(d is not None for d in decisions):
            results['decision'] = self.decision.compute(decisions)
        
        # L3: 推理层（可选）
        # results['reasoning'] = ...
        
        # L4: 置信层（可选）
        confidences = [o.get('confidence') for o in agent_outputs]
        if all(c is not None for c in confidences):
            results['confidence'] = self.confidence.compute(confidences)
        
        # 融合
        results['final'] = self.fusion.fuse(results)
        
        return results
```
