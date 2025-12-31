"""
异常检测模块
基于一致性分数的异常Agent检测
"""

from typing import List, Dict, Tuple, Optional
import numpy as np


class AnomalyDetector:
    """基于一致性的异常检测器"""
    
    def __init__(self, 
                 semantic_threshold: float = 0.6,
                 decision_weight: float = 0.5,
                 semantic_weight: float = 0.5):
        """
        初始化异常检测器
        
        Args:
            semantic_threshold: 语义相似度阈值，低于此值认为异常
            decision_weight: 决策层权重
            semantic_weight: 语义层权重
        """
        self.semantic_threshold = semantic_threshold
        self.decision_weight = decision_weight
        self.semantic_weight = semantic_weight
    
    def detect_by_semantic(self, 
                           individual_scores: List[float],
                           threshold: float = None) -> List[int]:
        """
        基于语义相似度检测异常Agent
        
        Args:
            individual_scores: 每个Agent的语义一致性分数
            threshold: 阈值，低于此值认为异常
            
        Returns:
            异常Agent的索引列表
        """
        threshold = threshold or self.semantic_threshold
        return [i for i, score in enumerate(individual_scores) 
                if score < threshold]
    
    def detect_by_decision(self, minority_agents: List[int]) -> List[int]:
        """
        基于决策少数派检测异常Agent
        
        Args:
            minority_agents: 决策少数派Agent索引
            
        Returns:
            异常Agent索引
        """
        return minority_agents
    
    def detect_combined(self, 
                       individual_semantic: List[float],
                       minority_agents: List[int] = None,
                       semantic_threshold: float = None) -> Dict:
        """
        综合检测
        
        Returns:
            {
                'anomalies': List[int],  # 异常Agent索引
                'confidence': float,     # 检测置信度
                'method': str,           # 使用的检测方法
            }
        """
        threshold = semantic_threshold or self.semantic_threshold
        
        # 语义异常
        semantic_anomalies = set(self.detect_by_semantic(
            individual_semantic, threshold
        ))
        
        # 决策异常
        decision_anomalies = set(minority_agents or [])
        
        # 综合判断
        if semantic_anomalies and decision_anomalies:
            # 两者都检测到 - 高置信
            intersection = semantic_anomalies & decision_anomalies
            if intersection:
                return {
                    'anomalies': list(intersection),
                    'confidence': 0.9,
                    'method': 'both',
                }
            else:
                # 取并集，但置信度降低
                return {
                    'anomalies': list(semantic_anomalies | decision_anomalies),
                    'confidence': 0.6,
                    'method': 'union',
                }
        elif semantic_anomalies:
            return {
                'anomalies': list(semantic_anomalies),
                'confidence': 0.7,
                'method': 'semantic',
            }
        elif decision_anomalies:
            return {
                'anomalies': list(decision_anomalies),
                'confidence': 0.8,
                'method': 'decision',
            }
        else:
            return {
                'anomalies': [],
                'confidence': 1.0,
                'method': 'none',
            }
    
    def compute_anomaly_scores(self, 
                               individual_semantic: List[float],
                               minority_agents: List[int] = None) -> List[float]:
        """
        计算每个Agent的异常分数 (0=正常, 1=异常)
        
        Returns:
            异常分数列表
        """
        n = len(individual_semantic)
        scores = []
        
        for i in range(n):
            # 语义异常分数 = 1 - 语义相似度
            semantic_score = 1 - individual_semantic[i]
            
            # 决策异常分数
            decision_score = 1.0 if (minority_agents and i in minority_agents) else 0.0
            
            # 加权
            combined = (self.semantic_weight * semantic_score + 
                       self.decision_weight * decision_score)
            scores.append(combined)
        
        return scores


class AdaptiveThresholdDetector(AnomalyDetector):
    """自适应阈值异常检测器"""
    
    def __init__(self, base_threshold: float = 0.6, sensitivity: float = 1.5):
        super().__init__(semantic_threshold=base_threshold)
        self.sensitivity = sensitivity
        self.history = []
    
    def update_history(self, consistency_score: float):
        """更新历史记录"""
        self.history.append(consistency_score)
        # 保留最近100次
        if len(self.history) > 100:
            self.history = self.history[-100:]
    
    def get_adaptive_threshold(self) -> float:
        """根据历史计算自适应阈值"""
        if len(self.history) < 10:
            return self.semantic_threshold
        
        mean = np.mean(self.history)
        std = np.std(self.history)
        
        # 阈值 = 均值 - sensitivity * 标准差
        return max(0.3, mean - self.sensitivity * std)


# 测试代码
if __name__ == '__main__':
    detector = AnomalyDetector(semantic_threshold=0.6)
    
    # 模拟数据
    individual_semantic = [0.85, 0.82, 0.45]  # 第三个异常
    minority_agents = [2]  # 第三个决策不同
    
    result = detector.detect_combined(individual_semantic, minority_agents)
    print("检测结果:", result)
    
    scores = detector.compute_anomaly_scores(individual_semantic, minority_agents)
    print("异常分数:", scores)
