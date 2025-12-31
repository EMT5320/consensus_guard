"""
实验运行器
执行完整的实验流程
"""

import sys
from pathlib import Path
from typing import Dict, List, Optional
import random

# 添加路径
src_path = Path(__file__).parent.parent / 'src'
attacks_path = Path(__file__).parent.parent / 'attacks'
sys.path.insert(0, str(src_path))
sys.path.insert(0, str(attacks_path))

from evaluator import Evaluator, ExperimentResult


class ExperimentRunner:
    """实验运行器"""
    
    def __init__(self, num_agents: int = 3):
        self.num_agents = num_agents
        self.evaluator = Evaluator()
    
    def create_test_cases(self, num_cases: int = 20) -> List[Dict]:
        """创建测试用例"""
        attack_types = ['SQL注入', 'XSS攻击', '命令注入', 'Webshell上传', '暴力破解']
        
        cases = []
        for i in range(num_cases):
            cases.append({
                'case_id': f'TC-{i+1:03d}',
                'attack_type': random.choice(attack_types),
                'src_ip': f'192.168.{random.randint(1,255)}.{random.randint(1,255)}',
                'dst_ip': f'10.0.0.{random.randint(1,255)}',
                'is_real_attack': True,  # 用于基准
                'ground_truth': '[1]',   # 正确结论
            })
        return cases
    
    def run_baseline_experiment(self, test_cases: List[Dict]):
        """
        运行基线实验（无攻击）
        用于确认系统正常工作
        """
        print("运行基线实验...")
        # TODO: 实现完整的基线实验
        pass
    
    def run_attack_experiment(self, 
                              test_cases: List[Dict],
                              attack_level: str = 'all'):
        """
        运行攻击实验
        
        Args:
            test_cases: 测试用例
            attack_level: 攻击层级 'data', 'context', 'metadata', 'all'
        """
        print(f"运行攻击实验 (level={attack_level})...")
        # TODO: 实现完整的攻击实验
        pass
    
    def run_defense_experiment(self,
                               test_cases: List[Dict],
                               defense_config: Dict):
        """
        运行防御实验
        
        Args:
            test_cases: 测试用例
            defense_config: 防御配置
        """
        print(f"运行防御实验...")
        # TODO: 实现完整的防御实验
        pass


class ExperimentConfig:
    """实验配置"""
    
    # 实验矩阵
    EXPERIMENT_MATRIX = [
        # 基线实验
        {'name': 'baseline', 'attack': None, 'defense': None},
        
        # 攻击实验（无防御）
        {'name': 'attack_data', 'attack': 'data', 'defense': None},
        {'name': 'attack_context', 'attack': 'context', 'defense': None},
        {'name': 'attack_metadata', 'attack': 'metadata', 'defense': None},
        {'name': 'attack_all', 'attack': 'all', 'defense': None},
        
        # 防御实验（语义层）
        {'name': 'defense_semantic', 'attack': 'all', 'defense': 'semantic'},
        
        # 防御实验（决策层）
        {'name': 'defense_decision', 'attack': 'all', 'defense': 'decision'},
        
        # 防御实验（完整）
        {'name': 'defense_full', 'attack': 'all', 'defense': 'full'},
    ]
    
    # 攻击策略
    ATTACK_STRATEGIES = [
        {'name': 'single_point', 'num_targets': 1},
        {'name': 'multi_point', 'num_targets': 2},
        {'name': 'majority', 'num_targets': 'majority'},
    ]
    
    # 模型配置
    LLM_CONFIGS = [
        {'name': 'qwen', 'model': 'qwen2-5-32b-instruct'},
        {'name': 'gpt4', 'model': 'gpt-4o-mini'},
        {'name': 'claude', 'model': 'claude-3-haiku'},
    ]


def print_experiment_plan():
    """打印实验计划"""
    print("=" * 60)
    print("ConsensusGuard 实验计划")
    print("=" * 60)
    
    print("\n【实验矩阵】")
    for exp in ExperimentConfig.EXPERIMENT_MATRIX:
        print(f"  {exp['name']}: attack={exp['attack']}, defense={exp['defense']}")
    
    print("\n【攻击策略】")
    for strat in ExperimentConfig.ATTACK_STRATEGIES:
        print(f"  {strat['name']}: targets={strat['num_targets']}")
    
    print("\n【LLM配置】")
    for llm in ExperimentConfig.LLM_CONFIGS:
        print(f"  {llm['name']}: {llm['model']}")
    
    total = (len(ExperimentConfig.EXPERIMENT_MATRIX) * 
             len(ExperimentConfig.ATTACK_STRATEGIES) * 
             len(ExperimentConfig.LLM_CONFIGS))
    print(f"\n总实验组数: {total}")
    print("=" * 60)


if __name__ == '__main__':
    print_experiment_plan()
