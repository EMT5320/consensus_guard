# ConsensusGuard - 实验代码框架

## 项目结构

```
src/
├── consistency/          # 一致性度量模块
│   ├── __init__.py
│   ├── semantic.py       # L1: 语义层
│   ├── decision.py       # L2: 决策层
│   ├── reasoning.py      # L3: 推理层
│   ├── confidence.py     # L4: 置信层
│   └── fusion.py         # 融合模块
│
├── detector/             # 异常检测模块
│   ├── __init__.py
│   └── anomaly.py        # 异常检测算法
│
├── agents/               # 模拟Agent
│   ├── __init__.py
│   ├── base.py           # Agent基类
│   └── mock_agents.py    # 模拟Agent实现
│
├── utils/                # 工具函数
│   ├── __init__.py
│   └── embedding.py      # 嵌入计算
│
└── experiments/          # 实验脚本
    ├── run_baseline.py
    └── run_attack.py
```

## 安装依赖

```bash
pip install numpy sentence-transformers scipy
```

## 快速使用

```python
from consistency import MultiLevelConsistency
from detector import AnomalyDetector

# 初始化
consistency = MultiLevelConsistency()
detector = AnomalyDetector(threshold=0.3)

# 输入Agent输出
outputs = [
    {'text': '检测到SQL注入攻击', 'decision': '[1]'},
    {'text': '发现SQL注入特征', 'decision': '[1]'},
    {'text': '正常业务行为', 'decision': '[30]'},  # 异常
]

# 计算一致性
scores = consistency.compute(outputs)

# 检测异常
anomalies = detector.detect(outputs)
```
