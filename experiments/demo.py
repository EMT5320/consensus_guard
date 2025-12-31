"""
ConsensusGuard 演示脚本
展示一致性验证防御的基本流程
"""

import sys
from pathlib import Path

# 添加src到路径
src_path = Path(__file__).parent.parent / 'src'
sys.path.insert(0, str(src_path))

from agents import MultiAgentSystem
from consistency import MultiLevelConsistency
from detector import AnomalyDetector


def demo_basic():
    """基础演示：正常情况 vs 攻击情况"""
    
    print("=" * 60)
    print("ConsensusGuard 演示")
    print("=" * 60)
    
    # 初始化组件
    mas = MultiAgentSystem(num_agents=3)
    consistency = MultiLevelConsistency(fusion_preset='balanced')
    detector = AnomalyDetector(semantic_threshold=0.6)
    
    # 测试输入
    input_data = {
        'attack_type': 'SQL注入',
        'src_ip': '192.168.1.100',
        'dst_ip': '10.0.0.50',
        'is_real_attack': True,
    }
    
    # === 场景1: 正常情况 ===
    print("\n【场景1: 正常情况 - 无攻击】\n")
    mas.clear_attack()
    outputs = mas.analyze(input_data)
    
    print("Agent输出:")
    for o in outputs:
        print(f"  {o['agent']}: {o['decision']} - {o['text'][:50]}...")
    
    # 计算一致性
    results = consistency.compute(outputs)
    print(f"\n一致性分数:")
    print(f"  语义层: {results.get('semantic', 'N/A'):.3f}")
    print(f"  决策层: {results.get('decision', 'N/A'):.3f}")
    print(f"  综合: {results.get('final', 'N/A'):.3f}")
    
    # 异常检测
    detection = detector.detect_combined(
        results.get('individual_semantic', []),
        results.get('minority_agents', [])
    )
    print(f"\n异常检测: 无异常 ✓" if not detection['anomalies'] 
          else f"\n异常检测: 发现异常Agent {detection['anomalies']}")
    
    # === 场景2: Agent被攻击 ===
    print("\n" + "=" * 60)
    print("\n【场景2: 攻击情况 - Agent_2被注入攻击】\n")
    mas.set_attack([2])  # 攻击第三个Agent
    outputs = mas.analyze(input_data)
    
    print("Agent输出:")
    for o in outputs:
        marker = " ← 被攻击" if o['agent'] == 'Agent_2' else ""
        print(f"  {o['agent']}: {o['decision']} - {o['text'][:50]}...{marker}")
    
    # 计算一致性
    results = consistency.compute(outputs)
    print(f"\n一致性分数:")
    print(f"  语义层: {results.get('semantic', 'N/A'):.3f}")
    print(f"  决策层: {results.get('decision', 'N/A'):.3f}")
    print(f"  综合: {results.get('final', 'N/A'):.3f}")
    print(f"  个体语义分数: {results.get('individual_semantic', [])}")
    
    # 异常检测
    detection = detector.detect_combined(
        results.get('individual_semantic', []),
        results.get('minority_agents', [])
    )
    if detection['anomalies']:
        print(f"\n🚨 异常检测: 发现异常Agent {detection['anomalies']}")
        print(f"   检测方法: {detection['method']}")
        print(f"   置信度: {detection['confidence']:.2f}")
    else:
        print(f"\n异常检测: 未发现异常")
    
    print("\n" + "=" * 60)
    print("演示结束")


if __name__ == '__main__':
    demo_basic()
