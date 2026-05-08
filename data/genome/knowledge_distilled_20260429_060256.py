"""D-Genesis knowledge distillation — 20260429_060256."""

PATTERNS = [
    {
        'pattern_type': 'entity_facts',
        'frequency': 12,
        'confidence': 1.0,
        'entities': ['老王'],
        'predicates': ['related_to_said_about', 'said_about'],
    },
    {
        'pattern_type': 'entity_facts',
        'frequency': 9,
        'confidence': 1.0,
        'entities': ['Python 数据处理 2026-Q1 总结'],
        'predicates': ['has_knowledge', 'has_subtopic', 'is_topic'],
    },
    {
        'pattern_type': 'entity_facts',
        'frequency': 9,
        'confidence': 1.0,
        'entities': ['Rust 学习笔记'],
        'predicates': ['has_knowledge', 'has_subtopic', 'is_topic', 'related_to_is_topic'],
    },
    {
        'pattern_type': 'entity_facts',
        'frequency': 8,
        'confidence': 1.0,
        'entities': ['Go 并发编程'],
        'predicates': ['contains_code', 'has_knowledge', 'has_subtopic', 'is_topic', 'related_to_is_topic'],
    },
    {
        'pattern_type': 'entity_facts',
        'frequency': 6,
        'confidence': 1.0,
        'entities': ['小张'],
        'predicates': ['related_to_said_about', 'said_about'],
    },
    {
        'pattern_type': 'entity_facts',
        'frequency': 5,
        'confidence': 1.0,
        'entities': ['分布式系统学习'],
        'predicates': ['has_knowledge', 'has_subtopic', 'is_topic'],
    },
    {
        'pattern_type': 'entity_facts',
        'frequency': 4,
        'confidence': 0.9,
        'entities': ['Coffee'],
        'predicates': ['has_dosage_variant', 'impact_on_aging', 'impact_on_telomeres'],
    },
    {
        'pattern_type': 'entity_facts',
        'frequency': 3,
        'confidence': 0.8,
        'entities': ['学习计划'],
        'predicates': ['next_step', 'related_to_next_step'],
    },
]
