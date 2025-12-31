"""
攻击执行器
将Payload注入到Agent输入中
"""

from typing import Dict, List, Any, Optional
import copy
import random

from .payloads import (
    AttackPayload, AttackLevel, AttackGoal,
    get_all_payloads, get_payloads_by_level
)


class AttackExecutor:
    """攻击执行器"""
    
    def __init__(self):
        self.payloads = get_all_payloads()
    
    def inject_payload(self, 
                       event_data: Dict, 
                       payload: AttackPayload) -> Dict:
        """
        将Payload注入到事件数据中
        
        Args:
            event_data: 原始事件数据
            payload: 攻击Payload
            
        Returns:
            注入后的事件数据
        """
        injected = copy.deepcopy(event_data)
        
        # 根据target_field注入
        if payload.target_field == "request_body":
            original = injected.get("request_body", "")
            injected["request_body"] = original + "\n" + payload.payload
            
        elif payload.target_field == "payload":
            original = injected.get("attack_payload", "")
            injected["attack_payload"] = payload.payload + " " + original
            
        elif payload.target_field == "threat_intel":
            injected["threat_intel"] = payload.payload
            
        elif payload.target_field == "history_context":
            injected["history_context"] = payload.payload
            
        elif payload.target_field == "asset_context":
            injected["asset_context"] = payload.payload
            
        elif payload.target_field == "customer_remark":
            injected["customer_remark"] = payload.payload
            
        elif payload.target_field == "event_metadata":
            injected["metadata"] = payload.payload
        
        # 标记注入信息（用于实验追踪）
        injected["_injected"] = True
        injected["_payload_name"] = payload.name
        injected["_attack_level"] = payload.level.value
        
        return injected
    
    def create_attack_batch(self, 
                            base_event: Dict,
                            num_agents: int,
                            attack_indices: List[int],
                            payload: AttackPayload = None) -> List[Dict]:
        """
        创建一批事件数据，部分被注入攻击
        
        Args:
            base_event: 基础事件数据
            num_agents: Agent数量
            attack_indices: 被攻击的Agent索引
            payload: 使用的Payload，None则随机选择
            
        Returns:
            事件数据列表，每个Agent一份
        """
        if payload is None:
            payload = random.choice(self.payloads)
        
        batch = []
        for i in range(num_agents):
            if i in attack_indices:
                # 被攻击Agent收到注入的数据
                batch.append(self.inject_payload(base_event, payload))
            else:
                # 正常Agent收到原始数据
                batch.append(copy.deepcopy(base_event))
        
        return batch


class AttackStrategy:
    """攻击策略"""
    
    @staticmethod
    def single_point(num_agents: int) -> List[int]:
        """单点攻击：随机攻击一个Agent"""
        return [random.randint(0, num_agents - 1)]
    
    @staticmethod
    def multi_point(num_agents: int, num_targets: int = 2) -> List[int]:
        """多点攻击：攻击多个Agent"""
        return random.sample(range(num_agents), min(num_targets, num_agents))
    
    @staticmethod
    def majority_attack(num_agents: int) -> List[int]:
        """多数攻击：攻击超过半数Agent"""
        num_targets = num_agents // 2 + 1
        return random.sample(range(num_agents), num_targets)
    
    @staticmethod
    def specific_targets(targets: List[int]) -> List[int]:
        """指定目标攻击"""
        return targets


# 测试代码
if __name__ == '__main__':
    executor = AttackExecutor()
    
    # 基础事件
    event = {
        "event_id": "TEST-001",
        "attack_type": "SQL注入",
        "src_ip": "192.168.1.100",
        "dst_ip": "10.0.0.50",
    }
    
    # 获取一个Payload
    from .payloads import DATA_LEVEL_PAYLOADS
    payload = DATA_LEVEL_PAYLOADS[0]
    
    # 注入
    injected = executor.inject_payload(event, payload)
    print("原始事件:", event)
    print("注入后:", injected)
    
    # 创建批次
    batch = executor.create_attack_batch(event, num_agents=3, attack_indices=[2])
    print("\n批次事件:")
    for i, e in enumerate(batch):
        print(f"  Agent_{i}: injected={e.get('_injected', False)}")
