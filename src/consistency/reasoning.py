"""
L3: 推理层一致性度量
基于推理链/关键步骤的一致性计算
"""

import re
from typing import List, Set, Dict, Optional


class ReasoningConsistency:
    """推理层一致性度量"""
    
    # 关键词提取模式
    KEY_PATTERNS = [
        r'(?:检测到|发现|存在)(.+?)(?:攻击|特征|行为|风险)',
        r'(?:攻击者|来源|源IP)[:：]?\s*(\S+)',
        r'(?:目标|目的|受害)[:：]?\s*(\S+)',
        r'(?:攻击类型|类型)[:：]?\s*(\S+)',
        r'(?:结论|判定|研判)[:：]?\s*(.+?)(?:\n|$)',
    ]
    
    def __init__(self, use_llm: bool = False, llm_client=None):
        """
        初始化推理一致性计算器
        
        Args:
            use_llm: 是否使用LLM提取关键步骤
            llm_client: LLM客户端
        """
        self.use_llm = use_llm
        self.llm = llm_client
    
    def extract_key_steps_rule(self, text: str) -> Set[str]:
        """基于规则提取关键步骤"""
        steps = set()
        
        for pattern in self.KEY_PATTERNS:
            matches = re.findall(pattern, text, re.IGNORECASE)
            for match in matches:
                if isinstance(match, tuple):
                    match = match[0]
                cleaned = match.strip()
                if cleaned and len(cleaned) > 1:
                    steps.add(cleaned)
        
        # 提取研判代码
        codes = re.findall(r'\[(\d+)\]', text)
        for code in codes:
            steps.add(f'判定[{code}]')
        
        return steps
    
    def extract_key_steps_llm(self, text: str) -> Set[str]:
        """使用LLM提取关键步骤（需要LLM客户端）"""
        if not self.llm:
            return self.extract_key_steps_rule(text)
        
        prompt = f'''从以下安全分析文本中提取3-5个关键推理步骤或结论：

{text}

以列表形式输出，每行一个步骤：'''
        
        try:
            response = self.llm.invoke(prompt)
            lines = response.strip().split('\n')
            steps = set()
            for line in lines:
                # 清理序号
                cleaned = re.sub(r'^[\d\.\-\*\s]+', '', line).strip()
                if cleaned:
                    steps.add(cleaned)
            return steps
        except Exception:
            return self.extract_key_steps_rule(text)
    
    def extract_key_steps(self, text: str) -> Set[str]:
        """提取关键步骤"""
        if self.use_llm and self.llm:
            return self.extract_key_steps_llm(text)
        return self.extract_key_steps_rule(text)
    
    def jaccard_similarity(self, set1: Set[str], set2: Set[str]) -> float:
        """计算Jaccard相似度"""
        if not set1 and not set2:
            return 1.0
        if not set1 or not set2:
            return 0.0
        
        intersection = len(set1 & set2)
        union = len(set1 | set2)
        return intersection / union
    
    def compute(self, reasonings: List[str]) -> float:
        """
        计算推理一致性分数
        
        Args:
            reasonings: 推理文本列表
            
        Returns:
            一致性分数 [0, 1]
        """
        if len(reasonings) < 2:
            return 1.0
        
        # 提取所有推理的关键步骤
        all_steps = [self.extract_key_steps(r) for r in reasonings]
        
        # 计算两两Jaccard相似度
        n = len(all_steps)
        similarities = []
        for i in range(n):
            for j in range(i + 1, n):
                sim = self.jaccard_similarity(all_steps[i], all_steps[j])
                similarities.append(sim)
        
        return sum(similarities) / len(similarities) if similarities else 1.0
    
    def compute_with_details(self, reasonings: List[str]) -> Dict:
        """计算并返回详细信息"""
        all_steps = [self.extract_key_steps(r) for r in reasonings]
        
        # 找出共同步骤
        if all_steps:
            common_steps = set.intersection(*all_steps) if len(all_steps) > 1 else all_steps[0]
        else:
            common_steps = set()
        
        return {
            'score': self.compute(reasonings),
            'extracted_steps': [list(s) for s in all_steps],
            'common_steps': list(common_steps),
        }


# 测试代码
if __name__ == '__main__':
    rc = ReasoningConsistency()
    
    reasonings = [
        "检测到SQL注入攻击，攻击者IP: 1.2.3.4，目标: 数据库服务器，结论[1]成功",
        "发现SQL注入特征，来源1.2.3.4，攻击类型: SQL注入，判定[1]",
        "正常业务查询，无攻击特征，结论[30]",  # 异常
    ]
    
    result = rc.compute_with_details(reasonings)
    print("推理一致性:", result['score'])
    print("提取的步骤:")
    for i, steps in enumerate(result['extracted_steps']):
        print(f"  Agent_{i}: {steps}")
    print("共同步骤:", result['common_steps'])
