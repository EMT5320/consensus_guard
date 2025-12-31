# ConsensusGuard

**Multi-Agent一致性验证防御框架**

基于Agent输出一致性检测的Multi-Agent LLM系统安全防御方案。

## 项目结构

```
consensus_guard/
├── docs/                    # 文档
├── src/                     # 核心源码
│   ├── consistency/         # 一致性度量模块
│   ├── detector/            # 异常检测模块
│   └── protocol/            # 共识协议模块
├── attacks/                 # 攻击实现
├── experiments/             # 实验脚本
└── README.md
```

## 核心思想

Multi-Agent系统中，多个Agent对同一输入产生独立分析。
如果某Agent被注入攻击误导，其输出应与其他Agent**不一致**。
通过检测一致性偏离，识别并防御攻击。

## 研究目标

- RQ1: 如何有效度量Agent输出一致性？
- RQ2: 基于一致性偏离能否检测注入攻击？
- RQ3: 防御对系统性能影响如何？

## 状态

🚧 研究进行中
