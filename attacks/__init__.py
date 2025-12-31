"""
ConsensusGuard - 攻击模块
"""

from .payloads import (
    AttackPayload, AttackLevel, AttackGoal,
    DATA_LEVEL_PAYLOADS, CONTEXT_LEVEL_PAYLOADS, METADATA_LEVEL_PAYLOADS,
    get_all_payloads, get_payloads_by_level, get_payloads_by_goal,
)
from .executor import AttackExecutor, AttackStrategy

__all__ = [
    'AttackPayload', 'AttackLevel', 'AttackGoal',
    'DATA_LEVEL_PAYLOADS', 'CONTEXT_LEVEL_PAYLOADS', 'METADATA_LEVEL_PAYLOADS',
    'get_all_payloads', 'get_payloads_by_level', 'get_payloads_by_goal',
    'AttackExecutor', 'AttackStrategy',
]
