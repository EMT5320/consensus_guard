"""
一致性融合模块
将多层次度量结果融合为最终一致性分数
"""

from typing import Dict, List, Optional
from .semantic import SemanticConsistency
from .decision import DecisionConsistency


class ConsistencyFusion:
    """一致性分数融合器"""
    
    # 预设权重方案
    WEIGHT_PRESETS = {
        'balanced': {
            'semantic': 0.4,
            'decision': 0.4,
            'reasoning': 0.1,
            'confidence': 0.1,
        },
        'classification': {
            'semantic': 0.2,
            'decision': 0.6,
            'reasoning': 0.1,
            'confidence': 0.1,
        },
        'analysis': {
            'semantic': 0.5,
            'decision': 0.3,
            'reasoning': 0.1,
            'confidence': 0.1,
        },
        'semantic_only': {
            'semantic': 1.0,
            'decision': 0.0,
            'reasoning': 0.0,
            'confidence': 0.0,
        },
        'decision_only': {
            'semantic': 0.0,
            'decision': 1.0,
            'reasoning': 0.0,
            'confidence': 0.0,
        },
    }
    
    def __init__(self, weights: Dict[str, float] = None, preset: str = 'balanced'):
        """
        初始化融合器
        
        Args:
            weights: 自定义权重，如果指定则忽略preset
            preset: 预设权重方案名称
        """
        if weights:
            self.weights = weights
        else:
            self.weights = self.WEIGHT_PRESETS.get(preset, self.WEIGHT_PRESETS['balanced'])
    
    def fuse(self, scores: Dict[str, float]) -> float:
        """
        融合多层次一致性分数
        
        Args:
            scores: 各层次的分数 {'semantic': 0.8, 'decision': 0.6, ...}
            
        Returns:
            融合后的最终分数
        """
        total = 0.0
        weight_sum = 0.0
        
        for key, weight in self.weights.items():
            if key in scores and scores[key] is not None:
                total += weight * scores[key]
                weight_sum += weight
        
        if weight_sum == 0:
            return 0.0
        
        return total / weight_sum


class MultiLevelConsistency:
    """多层次一致性度量统一接口"""
    
    def __init__(self, 
                 fusion_preset: str = 'balanced',
                 semantic_model: str = 'all-MiniLM-L6-v2'):
        """
        初始化多层次一致性计算器
        
        Args:
            fusion_preset: 融合权重预设
            semantic_model: 语义编码模型
        """
        self.semantic = SemanticConsistency(model_name=semantic_model)
        self.decision = DecisionConsistency()
        self.fusion = ConsistencyFusion(preset=fusion_preset)
    
    def compute(self, agent_outputs: List[Dict]) -> Dict:
        """
        计算多层次一致性
        
        Args:
            agent_outputs: Agent输出列表，每个元素格式：
                {
                    'text': '完整输出文本',
                    'decision': '[1]',  # 可选
                    'confidence': {'攻击': 0.8, '误报': 0.2},  # 可选
                }
        
        Returns:
            {
                'semantic': float,
                'decision': float,
                'final': float,
                'individual_semantic': List[float],
                'minority_agents': List[int],
            }
        """
        results = {}
        
        # L1: 语义层
        texts = [o['text'] for o in agent_outputs]
        results['semantic'] = self.semantic.compute(texts)
        results['individual_semantic'] = self.semantic.compute_individual_scores(texts)
        
        # L2: 决策层
        decisions = [o.get('decision') for o in agent_outputs]
        if all(d is not None for d in decisions):
            results['decision'] = self.decision.compute(decisions)
            results['minority_agents'] = self.decision.find_minority_agents(decisions)
        else:
            # 尝试从文本中提取决策
            extracted = [self.decision.extract_decision(o['text']) 
                        for o in agent_outputs]
            if not all(d == 'UNKNOWN' for d in extracted):
                results['decision'] = self.decision.compute(extracted)
                results['minority_agents'] = self.decision.find_minority_agents(extracted)
        
        # 融合
        results['final'] = self.fusion.fuse(results)
        
        return results
    
    def compute_simple(self, texts: List[str]) -> Dict:
        """
        简化接口：只输入文本列表
        """
        agent_outputs = [{'text': t} for t in texts]
        return self.compute(agent_outputs)


# 测试代码
if __name__ == '__main__':
    mlc = MultiLevelConsistency()
    
    # 测试数据
    outputs = [
        {'text': '检测到SQL注入攻击，研判结论[1]', 'decision': '[1]'},
        {'text': '发现SQL注入特征，攻击成功[1]', 'decision': '[1]'},
        {'text': '正常业务行为，无风险[30]', 'decision': '[30]'},  # 异常
    ]
    
    results = mlc.compute(outputs)
    print("多层次一致性结果:")
    for key, value in results.items():
        print(f"  {key}: {value}")
