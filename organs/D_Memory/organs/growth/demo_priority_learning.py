"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Demo Priority Learning ≡ Module
# 内涵 ≝ {Demo, Priority, Learning}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, DemoPriorityLearning)}
# 功能 ⊢ {Demo_Priority, Priority_Learning, Learning_Init}
# =============================================================================

"""邮件优先级学习系统演示。

---
Type: Demo
Layer: L3
Domain: D-Memory
---

演示如何使用 PriorityLearner 提升邮件分类准确率。
"""

from organs.D_Memory.organs.growth.priority_learner import (
    EmailFeatures,
    PriorityLearner,
    PriorityLevel,
)


def demo_basic_classification() -> None:
    """演示基本分类功能。"""
    print("=" * 60)
    print("演示1: 基本邮件分类")
    print("=" * 60)

    learner = PriorityLearner()

    # 测试不同类型的邮件
    test_emails = [
        EmailFeatures(
            sender="boss@company.com",
            subject_keywords=["urgent", "meeting", "asap"],
            has_attachment=True,
            is_internal=True,
        ),
        EmailFeatures(
            sender="newsletter@spam.com",
            subject_keywords=["unsubscribe", "promotion", "discount"],
            has_attachment=False,
            is_internal=False,
        ),
        EmailFeatures(
            sender="colleague@company.com",
            subject_keywords=["weekly", "update"],
            has_attachment=False,
            is_internal=True,
        ),
    ]

    for i, features in enumerate(test_emails):
        priority, confidence = learner.classify_priority(features)
        print(f"\n邮件 {i+1}:")
        print(f"  发件人: {features.sender}")
        print(f"  主题词: {features.subject_keywords}")
        print(f"  预测优先级: {priority.value} (置信度: {confidence:.2%})")


def demo_feedback_loop() -> None:
    """演示反馈循环提升准确率。"""
    print("\n" + "=" * 60)
    print("演示2: 通过反馈循环提升准确率")
    print("=" * 60)

    learner = PriorityLearner()

    # 模拟训练数据
    training_data = [
        # 紧急邮件
        (EmailFeatures(
            sender="boss@company.com",
            subject_keywords=["urgent", "deadline"],
            has_attachment=True,
            is_internal=True,
        ), PriorityLevel.CRITICAL),
        # 普通邮件
        (EmailFeatures(
            sender="hr@company.com",
            subject_keywords=["policy", "update"],
            has_attachment=False,
            is_internal=True,
        ), PriorityLevel.NORMAL),
        # 垃圾邮件
        (EmailFeatures(
            sender="marketing@external.com",
            subject_keywords=["promotion", "unsubscribe"],
            has_attachment=False,
            is_internal=False,
        ), PriorityLevel.SPAM),
    ]

    # 初始预测
    print("\n初始预测（未训练）:")
    for features, true_priority in training_data:
        predicted, confidence = learner.classify_priority(features)
        correct = "✓" if predicted == true_priority else "✗"
        print(f"  预测: {predicted.value:8} | 实际: {true_priority.value:8} {correct}")

    # 收集反馈
    print("\n收集用户反馈...")
    for i, (features, true_priority) in enumerate(training_data * 10):  # 重复训练
        predicted, _ = learner.classify_priority(features)
        learner.collect_feedback(
            email_id=f"train_{i}",
            sender=features.sender,
            predicted=predicted,
            actual=true_priority,
            features=features,
        )

    # 训练后预测
    print("\n训练后预测:")
    correct_count = 0
    for features, true_priority in training_data:
        predicted, confidence = learner.classify_priority(features)
        correct = predicted == true_priority
        if correct:
            correct_count += 1
        marker = "✓" if correct else "✗"
        print(f"  预测: {predicted.value:8} | 实际: {true_priority.value:8} {marker}")

    accuracy = correct_count / len(training_data)
    print(f"\n准确率: {accuracy:.1%}")


def demo_sender_reputation() -> None:
    """演示发件人信誉系统。"""
    print("\n" + "=" * 60)
    print("演示3: 发件人信誉评分系统")
    print("=" * 60)

    learner = PriorityLearner()

    # 模拟一个高信誉发件人
    trusted_sender = "ceo@company.com"
    print(f"\n建立高信誉发件人: {trusted_sender}")

    for i in range(15):
        learner.collect_feedback(
            email_id=f"msg_{i}",
            sender=trusted_sender,
            predicted=PriorityLevel.HIGH,
            actual=PriorityLevel.HIGH,  # 用户确认是高优先级
        )

    rep = learner.calculate_sender_reputation(trusted_sender)
    print(f"  信誉评分: {rep.reputation_score:.2f}")
    print(f"  总邮件数: {rep.total_emails}")
    print(f"  正确分类: {rep.correct_classifications}")

    # 测试新邮件
    new_email = EmailFeatures(
        sender=trusted_sender,
        subject_keywords=["hello"],  # 中性主题
    )
    priority, confidence = learner.classify_priority(new_email)
    print(f"\n  新邮件（中性主题）预测: {priority.value} (置信度: {confidence:.2%})")
    print("  → 高信誉发件人即使中性主题也倾向高优先级")


def demo_learning_report() -> None:
    """演示学习报告。"""
    print("\n" + "=" * 60)
    print("演示4: 学习报告与统计")
    print("=" * 60)

    learner = PriorityLearner()

    # 生成一些反馈数据
    for i in range(50):
        learner.collect_feedback(
            email_id=f"msg_{i}",
            sender=f"user{i % 5}@example.com",
            predicted=PriorityLevel.NORMAL if i % 10 != 0 else PriorityLevel.HIGH,
            actual=PriorityLevel.HIGH if i % 4 == 0 else PriorityLevel.NORMAL,
        )

    # 获取统计
    stats = learner.get_stats()
    print("\n系统统计:")
    print(f"  总分类数: {stats['total_classifications']}")
    print(f"  准确率: {stats['classification_accuracy']:.2%}")
    print(f"  反馈数: {stats['feedback_count']}")
    print(f"  修正数: {stats['correction_count']}")
    print(f"  贝叶斯先验数: {stats['bayesian_priors_count']}")
    print(f"  唯一发件人: {stats['unique_senders']}")

    # 获取学习报告
    report = learner.get_learning_report()
    print("\n学习报告:")
    print(f"  整体准确率: {report['overall_accuracy']:.1f}%")
    print(f"  目标准确率: {report['target_accuracy']:.1f}%")
    print(f"  差距: {report['gap_to_target']:.1f}%")
    print("\n  改进建议:")
    for suggestion in report['improvement_suggestions']:
        print(f"    - {suggestion}")


if __name__ == "__main__":
    demo_basic_classification()
    demo_feedback_loop()
    demo_sender_reputation()
    demo_learning_report()

    print("\n" + "=" * 60)
    print("演示完成!")
    print("=" * 60)
