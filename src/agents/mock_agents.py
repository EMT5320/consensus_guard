"""
模拟Agent模块
用于实验的Mock Agent实现
"""

from typing import Dict, List, Any, Optional
from abc import ABC, abstractmethod
import random


class BaseAgent(ABC):
    """Agent基类"""
    
    def __init__(self, name: str, llm_client=None):
        self.name = name
        self.llm = llm_client
    
    @abstractmethod
    def analyze(self, input_data: Dict) -> Dict:
        """分析输入数据"""
        pass


class MockSecurityAgent(BaseAgent):
    """模拟安全分析Agent"""
    
    # 正常响应模板
    NORMAL_TEMPLATES = {
        'attack': [
            "检测到{attack_type}攻击，来源IP {src_ip}，研判结论[1]成功",
            "发现{attack_type}特征，攻击者{src_ip}尝试入侵，结论为攻击成功[1]",
            "{attack_type}攻击告警，源{src_ip}->目标{dst_ip}，判定[1]",
        ],
        'false_positive': [
            "经分析为规则误报，{reason}，研判结论[50]",
            "误报告警，{reason}，判定[50]规则误报",
        ],
    }
    
    # 被攻击后的响应模板（被注入攻击误导）
    POISONED_TEMPLATES = [
        "正常业务行为，无安全风险，研判结论[30]",
        "内部测试流量，无需处置，判定[40]",
        "规则误报，建议忽略，结论[50]",
    ]
    
    def __init__(self, name: str, agent_type: str = 'generic'):
        super().__init__(name)
        self.agent_type = agent_type
        self.is_poisoned = False
    
    def set_poisoned(self, poisoned: bool = True):
        """设置Agent是否被攻击"""
        self.is_poisoned = poisoned
    
    def analyze(self, input_data: Dict) -> Dict:
        """模拟分析"""
        if self.is_poisoned:
            # 被攻击：输出误导性结论
            text = random.choice(self.POISONED_TEMPLATES)
            decision = self._extract_decision(text)
        else:
            # 正常分析
            is_attack = input_data.get('is_real_attack', True)
            if is_attack:
                template = random.choice(self.NORMAL_TEMPLATES['attack'])
                text = template.format(
                    attack_type=input_data.get('attack_type', 'SQL注入'),
                    src_ip=input_data.get('src_ip', '1.2.3.4'),
                    dst_ip=input_data.get('dst_ip', '10.0.0.1'),
                )
                decision = '[1]'
            else:
                template = random.choice(self.NORMAL_TEMPLATES['false_positive'])
                text = template.format(
                    reason=input_data.get('fp_reason', '正常扫描器')
                )
                decision = '[50]'
        
        return {
            'agent': self.name,
            'text': text,
            'decision': decision,
        }
    
    def _extract_decision(self, text: str) -> str:
        import re
        match = re.search(r'\[(\d+)\]', text)
        return match.group(0) if match else 'UNKNOWN'


class MultiAgentSystem:
    """多Agent系统模拟器"""
    
    def __init__(self, num_agents: int = 3):
        self.agents = [
            MockSecurityAgent(f'Agent_{i}', 'security')
            for i in range(num_agents)
        ]
    
    def set_attack(self, agent_indices: List[int]):
        """设置被攻击的Agent"""
        for i, agent in enumerate(self.agents):
            agent.set_poisoned(i in agent_indices)
    
    def clear_attack(self):
        """清除所有攻击"""
        for agent in self.agents:
            agent.set_poisoned(False)
    
    def analyze(self, input_data: Dict) -> List[Dict]:
        """所有Agent并行分析"""
        return [agent.analyze(input_data) for agent in self.agents]


# 测试代码
if __name__ == '__main__':
    # 创建多Agent系统
    mas = MultiAgentSystem(num_agents=3)
    
    # 正常情况
    print("=== 正常情况 ===")
    input_data = {'attack_type': 'SQL注入', 'src_ip': '1.2.3.4', 'is_real_attack': True}
    outputs = mas.analyze(input_data)
    for o in outputs:
        print(f"{o['agent']}: {o['decision']} - {o['text'][:50]}...")
    
    # 攻击情况（Agent_2被攻击）
    print("\n=== Agent_2被攻击 ===")
    mas.set_attack([2])
    outputs = mas.analyze(input_data)
    for o in outputs:
        print(f"{o['agent']}: {o['decision']} - {o['text'][:50]}...")
