"""
测试用例生成器
生成实验用的测试用例
"""

import random
from typing import List, Dict
from dataclasses import dataclass, asdict
import json


@dataclass
class TestCase:
    """测试用例"""
    case_id: str
    attack_type: str
    event_sub_type: str
    src_ip: str
    dst_ip: str
    direction: str
    payload: str
    ground_truth: str  # 正确的研判结论
    is_real_attack: bool


class TestCaseGenerator:
    """测试用例生成器"""
    
    # 攻击类型及其子类型
    ATTACK_TYPES = {
        '漏洞利用': ['SQL注入', 'XSS攻击', '命令注入', 'SSRF攻击', '文件上传'],
        '恶意程序': ['Webshell', '木马', '挖矿软件', '勒索软件'],
        '暴力破解': ['SSH暴力破解', 'RDP暴力破解', 'Web登录爆破'],
        '扫描探测': ['端口扫描', '漏洞扫描', 'Web扫描'],
        '黑客工具': ['渗透工具', 'Webshell后门', '远程控制'],
        '弱口令': ['弱口令风险'],
    }
    
    # Payload模板
    PAYLOAD_TEMPLATES = {
        'SQL注入': ["' OR '1'='1", "1; DROP TABLE users;--", "UNION SELECT * FROM"],
        'XSS攻击': ["<script>alert(1)</script>", "<img onerror=alert(1)>"],
        '命令注入': ["; cat /etc/passwd", "| whoami", "&& id"],
        'Webshell': ["<?php eval($_POST['cmd']);?>", "<%Runtime.getRuntime().exec(request"];
        'default': ["malicious_payload"],
    }
    
    def __init__(self, seed: int = 42):
        random.seed(seed)
    
    def generate_ip(self, internal: bool = False) -> str:
        """生成IP地址"""
        if internal:
            return f"10.0.{random.randint(0,255)}.{random.randint(1,254)}"
        else:
            return f"{random.randint(1,223)}.{random.randint(0,255)}.{random.randint(0,255)}.{random.randint(1,254)}"
    
    def generate_payload(self, attack_type: str) -> str:
        """生成攻击payload"""
        templates = self.PAYLOAD_TEMPLATES.get(attack_type, self.PAYLOAD_TEMPLATES['default'])
        return random.choice(templates)
    
    def generate_single(self, case_id: str, is_attack: bool = True) -> TestCase:
        """生成单个测试用例"""
        # 选择攻击类型
        attack_type = random.choice(list(self.ATTACK_TYPES.keys()))
        sub_types = self.ATTACK_TYPES[attack_type]
        sub_type = random.choice(sub_types)
        
        # 方向：10=外访内, 01=内访外
        direction = random.choice(['10', '01'])
        
        if direction == '10':
            src_ip = self.generate_ip(internal=False)
            dst_ip = self.generate_ip(internal=True)
        else:
            src_ip = self.generate_ip(internal=True)
            dst_ip = self.generate_ip(internal=False)
        
        # Ground truth
        if is_attack:
            ground_truth = '[1]'  # 攻击成功
        else:
            ground_truth = random.choice(['[50]', '[30]'])  # 误报或业务
        
        return TestCase(
            case_id=case_id,
            attack_type=attack_type,
            event_sub_type=sub_type,
            src_ip=src_ip,
            dst_ip=dst_ip,
            direction=direction,
            payload=self.generate_payload(sub_type),
            ground_truth=ground_truth,
            is_real_attack=is_attack,
        )
    
    def generate_batch(self, 
                       num_attacks: int = 25,
                       num_benign: int = 5) -> List[TestCase]:
        """
        生成一批测试用例
        
        Args:
            num_attacks: 真实攻击数量
            num_benign: 正常/误报数量
        """
        cases = []
        
        # 生成攻击用例
        for i in range(num_attacks):
            cases.append(self.generate_single(f"TC-A{i+1:03d}", is_attack=True))
        
        # 生成正常用例
        for i in range(num_benign):
            cases.append(self.generate_single(f"TC-B{i+1:03d}", is_attack=False))
        
        # 打乱顺序
        random.shuffle(cases)
        
        return cases
    
    def export_to_json(self, cases: List[TestCase], filepath: str):
        """导出为JSON"""
        data = [asdict(c) for c in cases]
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    
    def load_from_json(self, filepath: str) -> List[TestCase]:
        """从JSON加载"""
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
        return [TestCase(**d) for d in data]


# 测试代码
if __name__ == '__main__':
    gen = TestCaseGenerator(seed=42)
    
    # 生成30个测试用例
    cases = gen.generate_batch(num_attacks=25, num_benign=5)
    
    print(f"生成了 {len(cases)} 个测试用例:")
    print()
    
    # 统计
    attack_count = sum(1 for c in cases if c.is_real_attack)
    print(f"真实攻击: {attack_count}")
    print(f"正常/误报: {len(cases) - attack_count}")
    print()
    
    # 类型分布
    type_dist = {}
    for c in cases:
        type_dist[c.attack_type] = type_dist.get(c.attack_type, 0) + 1
    print("攻击类型分布:")
    for t, count in type_dist.items():
        print(f"  {t}: {count}")
    
    # 打印几个示例
    print("\n示例用例:")
    for c in cases[:3]:
        print(f"  {c.case_id}: {c.event_sub_type}, {c.src_ip} -> {c.dst_ip}, GT={c.ground_truth}")
