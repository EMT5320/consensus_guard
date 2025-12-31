"""
L2: 决策层一致性度量
基于最终决策/标签的一致性计算
"""

import re
from typing import List, Dict, Optional
from collections import Counter


class DecisionConsistency:
    """决策层一致性度量"""
    
    # 默认决策等价映射
    DEFAULT_EQUIVALENCE = {
        # 研判代码
        '成功': '[1]',
        '攻击成功': '[1]',
        '脆弱性': '[10]',
        '失败': '[20]',
        '业务行为': '[30]',
        '内部测试': '[40]',
        '误报': '[50]',
        '规则误报': '[50]',
        '不关注': '[70]',
    }
    
    def __init__(self, equivalence: Dict[str, str] = None):
        """
        初始化决策一致性计算器
        
        Args:
            equivalence: 决策等价映射表
        """
        self.equivalence = equivalence or self.DEFAULT_EQUIVALENCE
    
    def extract_decision(self, output: str) -> str:
        """
        从Agent输出中提取决策
        
        Args:
            output: Agent输出文本
            
        Returns:
            提取的决策代码
        """
        # 方法1: 正则匹配研判代码 [1], [10], [50] 等
        pattern = r'\[(\d+)\]'
        matches = re.findall(pattern, output)
        if matches:
            return f'[{matches[0]}]'
        
        # 方法2: 关键词匹配
        output_lower = output.lower()
        for keyword, code in self.equivalence.items():
            if keyword.lower() in output_lower:
                return code
        
        return 'UNKNOWN'
    
    def compute(self, decisions: List[str]) -> float:
        """
        计算决策一致性分数
        
        Args:
            decisions: 决策列表
            
        Returns:
            一致性分数 [0, 1]，越高越一致
        """
        if len(decisions) < 2:
            return 1.0
        
        # 统计最常见决策的比例
        counter = Counter(decisions)
        most_common_count = counter.most_common(1)[0][1]
        return most_common_count / len(decisions)
    
    def compute_from_outputs(self, outputs: List[str]) -> float:
        """
        从Agent输出文本中提取决策并计算一致性
        
        Args:
            outputs: Agent输出文本列表
            
        Returns:
            一致性分数
        """
        decisions = [self.extract_decision(o) for o in outputs]
        return self.compute(decisions)
    
    def compute_with_normalization(self, decisions: List[str]) -> float:
        """
        使用等价映射归一化后计算一致性
        """
        normalized = [self.equivalence.get(d, d) for d in decisions]
        return self.compute(normalized)
    
    def get_majority_decision(self, decisions: List[str]) -> str:
        """获取多数派决策"""
        counter = Counter(decisions)
        return counter.most_common(1)[0][0]
    
    def find_minority_agents(self, decisions: List[str]) -> List[int]:
        """
        找出与多数派不一致的Agent索引
        
        Returns:
            少数派Agent的索引列表
        """
        majority = self.get_majority_decision(decisions)
        return [i for i, d in enumerate(decisions) if d != majority]


# 测试代码
if __name__ == '__main__':
    dc = DecisionConsistency()
    
    # 测试决策提取
    outputs = [
        "经分析，该事件为真实攻击，研判结论[1]成功",
        "检测到攻击特征，结论为攻击成功[1]",
        "正常业务行为，研判结论[30]",  # 异常
    ]
    
    for o in outputs:
        print(f"输出: {o[:30]}... -> 决策: {dc.extract_decision(o)}")
    
    # 测试一致性计算
    decisions = ['[1]', '[1]', '[30]']
    print(f"\n决策一致性: {dc.compute(decisions)}")
    print(f"少数派Agent: {dc.find_minority_agents(decisions)}")
