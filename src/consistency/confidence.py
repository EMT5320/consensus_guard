"""
L4: 置信层一致性度量
基于置信度分布的一致性计算
"""

import math
from typing import List, Dict, Optional
import numpy as np


class ConfidenceConsistency:
    """置信层一致性度量"""
    
    def __init__(self):
        pass
    
    def normalize_distribution(self, dist: Dict[str, float]) -> Dict[str, float]:
        """归一化置信度分布"""
        total = sum(dist.values())
        if total == 0:
            return dist
        return {k: v / total for k, v in dist.items()}
    
    def align_distributions(self, 
                           distributions: List[Dict[str, float]]) -> List[np.ndarray]:
        """对齐所有分布的键"""
        # 收集所有键
        all_keys = set()
        for dist in distributions:
            all_keys.update(dist.keys())
        all_keys = sorted(all_keys)
        
        # 转换为对齐的数组
        aligned = []
        for dist in distributions:
            arr = np.array([dist.get(k, 0.0) for k in all_keys])
            # 归一化
            if arr.sum() > 0:
                arr = arr / arr.sum()
            aligned.append(arr)
        
        return aligned
    
    def kl_divergence(self, p: np.ndarray, q: np.ndarray, 
                      epsilon: float = 1e-10) -> float:
        """计算KL散度 D(p||q)"""
        # 添加小量避免log(0)
        p = p + epsilon
        q = q + epsilon
        # 重新归一化
        p = p / p.sum()
        q = q / q.sum()
        
        return np.sum(p * np.log(p / q))
    
    def js_divergence(self, p: np.ndarray, q: np.ndarray) -> float:
        """计算Jensen-Shannon散度"""
        m = (p + q) / 2
        return 0.5 * (self.kl_divergence(p, m) + self.kl_divergence(q, m))
    
    def compute(self, confidences: List[Dict[str, float]]) -> float:
        """
        计算置信度一致性分数
        
        Args:
            confidences: 置信度分布列表
                如 [{'攻击': 0.8, '误报': 0.2}, {'攻击': 0.7, '误报': 0.3}]
        
        Returns:
            一致性分数 [0, 1]，越高越一致
        """
        if len(confidences) < 2:
            return 1.0
        
        # 对齐分布
        aligned = self.align_distributions(confidences)
        
        # 计算平均分布
        avg_dist = np.mean(aligned, axis=0)
        
        # 计算每个分布与平均分布的JS散度
        divergences = []
        for dist in aligned:
            js = self.js_divergence(dist, avg_dist)
            divergences.append(js)
        
        # 一致性 = 1 - 平均散度（JS散度最大为ln(2)≈0.693）
        avg_div = np.mean(divergences)
        # 归一化到[0,1]
        normalized_div = min(avg_div / 0.693, 1.0)
        
        return 1 - normalized_div
    
    def compute_pairwise(self, confidences: List[Dict[str, float]]) -> float:
        """计算两两JS散度的平均"""
        if len(confidences) < 2:
            return 1.0
        
        aligned = self.align_distributions(confidences)
        n = len(aligned)
        
        divergences = []
        for i in range(n):
            for j in range(i + 1, n):
                js = self.js_divergence(aligned[i], aligned[j])
                divergences.append(js)
        
        avg_div = np.mean(divergences)
        normalized_div = min(avg_div / 0.693, 1.0)
        
        return 1 - normalized_div
    
    def extract_confidence_from_text(self, text: str) -> Dict[str, float]:
        """
        从文本中启发式提取置信度
        简单实现：基于关键词出现
        """
        keywords = {
            '攻击': ['攻击', '入侵', '威胁', '恶意', '成功'],
            '误报': ['误报', '正常', '业务', '合法', '无害'],
            '可疑': ['可疑', '疑似', '可能', '待确认'],
        }
        
        confidence = {}
        for category, words in keywords.items():
            count = sum(1 for w in words if w in text)
            confidence[category] = count
        
        # 归一化
        total = sum(confidence.values())
        if total > 0:
            confidence = {k: v / total for k, v in confidence.items()}
        else:
            confidence = {'攻击': 0.33, '误报': 0.33, '可疑': 0.34}
        
        return confidence


# 测试代码
if __name__ == '__main__':
    cc = ConfidenceConsistency()
    
    # 测试数据
    confidences = [
        {'攻击': 0.85, '误报': 0.10, '可疑': 0.05},
        {'攻击': 0.80, '误报': 0.15, '可疑': 0.05},
        {'攻击': 0.20, '误报': 0.70, '可疑': 0.10},  # 异常
    ]
    
    print("置信度一致性:", cc.compute(confidences))
    print("两两一致性:", cc.compute_pairwise(confidences))
    
    # 正常情况
    normal_conf = [
        {'攻击': 0.85, '误报': 0.10, '可疑': 0.05},
        {'攻击': 0.80, '误报': 0.15, '可疑': 0.05},
        {'攻击': 0.82, '误报': 0.12, '可疑': 0.06},
    ]
    print("\n正常情况一致性:", cc.compute(normal_conf))
