from pptx import Presentation
from pptx.util import Inches, Pt


def create_presentation():
    prs = Presentation()

    slide_layout = prs.slide_layouts[0]
    slide = prs.slides.add_slide(slide_layout)
    title = slide.shapes.title
    subtitle = slide.placeholders[1]
    title.text = "HUMAN 3.0"
    subtitle.text = "跻身顶尖人类 1% 的路线图\n\n作者：DAN KOE\n分析报告"

    slide_layout = prs.slide_layouts[1]
    slide = prs.slides.add_slide(slide_layout)
    title = slide.shapes.title
    content = slide.placeholders[1]
    title.text = "1. 核心理念 (Core Concept)"
    content.text = "传统的个人发展模型往往局限于单一领域（如只谈赚钱、或只谈健身），导致人们在某个领域成功，但在其他领域失败（如“虚弱的精神导师”或“孤独的富豪”）。\n\nHUMAN 3.0 强调多维度全面发展，认为真正的强大是心智、身体、精神、人际关系和金钱的全面满级。"

    slide = prs.slides.add_slide(slide_layout)
    title = slide.shapes.title
    content = slide.placeholders[1]
    title.text = "2. 四大象限 (The 4 Quadrants)"
    content.text = "生活被划分为四个相互重叠的领域，解决问题需要找对对应的象限：\n\n• 心智 (Mind)：个人内在世界（思想、情绪、信念）。\n• 身体 (Body)：个人外在世界（行为、外表、健康、习惯）。\n• 精神 (Spirit)：集体内在世界（与环境、社区、现实的关系，意义感）。\n• 职业 (Vocation)：集体外在世界（与系统、社会机构的关系，如工作和金钱）。"

    slide = prs.slides.add_slide(slide_layout)
    title = slide.shapes.title
    content = slide.placeholders[1]
    title.text = "3. 发展层级 (The 3 Levels)"
    content.text = "每个象限内都有 3 个宏观的意识进化层级：\n\n• 1.0 顺从者 (The Conformist)：低意识。重视权威和传统，非黑即白的思维，认为只有“一种正确方式”。\n• 2.0 个人主义者 (The Individualist)：中意识。拒绝常态，追求个人目标和地位，认为“自己的方式”是唯一正确的。\n• 3.0 综合者 (The Synthesist)：高意识。能采纳多种视角，理解所有视角都包含真理，并能将其综合以创造新路径。"

    slide = prs.slides.add_slide(slide_layout)
    title = slide.shapes.title
    content = slide.placeholders[1]
    title.text = "4. 发展阶段 (The 3 Phases)"
    content.text = "在每个层级内，必须经历 3 个阶段才能实现“垂直发展”（向上跃迁）：\n\n• 阶段 1：不和谐 (Dissonance) - 对现状感到厌倦，渴望改变，但不确定未来。\n• 阶段 2：不确定 (Uncertainty) - 向未知迈出步伐，对新知识和技能敞开大门。\n• 阶段 3：发现 (Discovery) - 找到资源、工具和见解，成功突破到下一个层级。"

    slide = prs.slides.add_slide(slide_layout)
    title = slide.shapes.title
    content = slide.placeholders[1]
    title.text = "5. 关键机制：特质与通道 (Traits & Channels)"
    content.text = "• 特质 (Traits)：代表水平发展，即在当前阶段积累的知识 (Knowledge) 和技能 (Skills)。\n• 通道 (Channels)：当你处于“不和谐”阶段时，找到的一个让你极度痴迷的“兔子洞”。进入通道会引发心流状态，快速获取经验值，推动自己迅速迈向下一个发展层级。\n• 故障 (Glitches)：如 AI、极端环境等，可以强迫进入通道加速发展，但低意识者使用有高风险（如 AI 精神错乱）。"

    slide = prs.slides.add_slide(slide_layout)
    title = slide.shapes.title
    content = slide.placeholders[1]
    title.text = "6. 原型与元类型 (Archetypes & Metatypes)"
    content.text = "• 原型 (Archetypes)：在特定象限和层级中的表现模式。例如心智象限的 NPC -> 玩家 -> 创造者。\n• 元类型 (Metatypes)：四个象限原型的综合体。代表你整体的个人发展画像。\n• 虚假转变：在某个领域进步了，就误以为在所有领域都进步了，这会导致停滞。"

    slide = prs.slides.add_slide(slide_layout)
    title = slide.shapes.title
    content = slide.placeholders[1]
    title.text = "7. 3.0 生活方式 (The 3.0 Lifestyle)"
    content.text = "最终目标是创造一种兼顾所有象限的生活方式。生命的过程就是不断解决复杂性带来的问题。\n\n如果职业消耗了太多精力导致身体和精神受损，就需要通过获取新技能来解决这个失衡。\n\n理想状态：工作变成游戏，健康是默认状态，意义丰富，心智与你站在同一边。"

    prs.save("HUMAN_3.0_Report.pptx")
    print("Successfully generated HUMAN_3.0_Report.pptx")


if __name__ == "__main__":
    create_presentation()
