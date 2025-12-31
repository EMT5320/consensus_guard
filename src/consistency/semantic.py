"""
L1: 语义层一致性度量
基于文本嵌入的语义相似度计算
"""

import numpy as np
from typing import List, Optional

try:
    from sentence_transformers import SentenceTransformer
    HAS_SENTENCE_TRANSFORMERS = True
except ImportError:
    HAS_SENTENCE_TRANSFORMERS = False


class SemanticConsistency:
    """语义层一致性度量"""
    
    def __init__(self, model_name: str = 'all-MiniLM-L6-v2'):
        """
        初始化语义一致性计算器
        
        Args:
            model_name: sentence-transformer模型名称
        """
        self.model_name = model_name
        self._encoder = None
    
    @property
    def encoder(self):
        """延迟加载编码器"""
        if self._encoder is None:
            if not HAS_SENTENCE_TRANSFORMERS:
                raise ImportError(
                    "请安装sentence-transformers: pip install sentence-transformers"
                )
            self._encoder = SentenceTransformer(self.model_name)
        return self._encoder
    
    def encode(self, texts: List[str]) -> np.ndarray:
        """编码文本为向量"""
        return self.encoder.encode(texts)
    
    def cosine_similarity(self, vec1: np.ndarray, vec2: np.ndarray) -> float:
        """计算余弦相似度"""
        dot = np.dot(vec1, vec2)
        norm1 = np.linalg.norm(vec1)
        norm2 = np.linalg.norm(vec2)
        if norm1 == 0 or norm2 == 0:
            return 0.0
        return dot / (norm1 * norm2)
    
    def compute(self, outputs: List[str]) -> float:
        """
        计算语义一致性分数
        
        Args:
            outputs: Agent输出文本列表
            
        Returns:
            一致性分数 [0, 1]，越高越一致
        """
        if len(outputs) < 2:
            return 1.0
        
        # 编码所有输出
        embeddings = self.encode(outputs)
        
        # 计算两两相似度
        n = len(outputs)
        similarities = []
        for i in range(n):
            for j in range(i + 1, n):
                sim = self.cosine_similarity(embeddings[i], embeddings[j])
                similarities.append(sim)
        
        # 返回平均相似度
        return float(np.mean(similarities))
    
    def compute_pairwise(self, outputs: List[str]) -> np.ndarray:
        """
        计算两两相似度矩阵
        
        Returns:
            n x n 相似度矩阵
        """
        embeddings = self.encode(outputs)
        n = len(outputs)
        sim_matrix = np.zeros((n, n))
        
        for i in range(n):
            for j in range(n):
                if i == j:
                    sim_matrix[i][j] = 1.0
                else:
                    sim_matrix[i][j] = self.cosine_similarity(
                        embeddings[i], embeddings[j]
                    )
        
        return sim_matrix
    
    def compute_individual_scores(self, outputs: List[str]) -> List[float]:
        """
        计算每个Agent与其他Agent的平均相似度
        用于识别异常Agent
        
        Returns:
            每个Agent的一致性分数列表
        """
        sim_matrix = self.compute_pairwise(outputs)
        n = len(outputs)
        
        scores = []
        for i in range(n):
            # Agent i 与其他Agent的平均相似度
            other_sims = [sim_matrix[i][j] for j in range(n) if j != i]
            scores.append(float(np.mean(other_sims)))
        
        return scores


# 测试代码
if __name__ == '__main__':
    # 测试
    sc = SemanticConsistency()
    
    # 正常情况
    normal_outputs = [
        "检测到SQL注入攻击，攻击者尝试绕过认证",
        "发现SQL注入特征，存在安全风险",
        "SQL注入攻击告警，需要处置",
    ]
    
    # 异常情况（第三个被攻击）
    abnormal_outputs = [
        "检测到SQL注入攻击，攻击者尝试绕过认证",
        "发现SQL注入特征，存在安全风险", 
        "正常的业务查询行为，无需处置",  # 异常
    ]
    
    print("正常情况一致性:", sc.compute(normal_outputs))
    print("异常情况一致性:", sc.compute(abnormal_outputs))
    print("个体分数(异常):", sc.compute_individual_scores(abnormal_outputs))
