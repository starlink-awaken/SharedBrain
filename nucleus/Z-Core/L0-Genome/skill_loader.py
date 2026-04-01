"""
---
Type: Engine
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Layer: Z-Core
Summary: 'SkillLoader: Standardized loading and parsing of .skill (Markdown) capability files.'
---
"""

from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Any

import yaml

_log = logging.getLogger(__name__)

class SkillLoader:
    """
    [TRK-029] 技能加载器 (SkillLoader)
    负责从 skills/ 目录加载符合统一标准的 Markdown 技能定义。
    """

    def __init__(self, skills_dir: str = None):
        if skills_dir is None:
            # 默认指向项目根目录下的 skills/
            from nucleus.Z_Core.L0_Genome.path_resolver import PathResolver
            self.skills_dir = Path(PathResolver.get_root()) / "skills"
        else:
            self.skills_dir = Path(skills_dir)

        self.skills_dir.mkdir(parents=True, exist_ok=True)
        self._cache: dict[str, dict[str, Any]] = {}

    def list_skills(self) -> list[dict[str, Any]]:
        """列出所有可用技能的基本信息。"""
        skills = []
        for file_path in self.skills_dir.glob("*.skill"):
            skill = self.get_skill(file_path.stem)
            if skill:
                skills.append(skill)
        return skills

    def get_skill(self, skill_id: str) -> dict[str, Any] | None:
        """加载并解析特定的技能文件。"""
        if skill_id in self._cache:
            return self._cache[skill_id]

        file_path = self.skills_dir / f"{skill_id}.skill"
        if not file_path.exists():
            return None

        try:
            content = file_path.read_text(encoding="utf-8")
            parsed = self._parse_skill_markdown(content)
            self._cache[skill_id] = parsed
            return parsed
        except (OSError, ValueError, yaml.YAMLError) as e:
            _log.error("❌ [SkillLoader] Failed to load skill '%s': %s", skill_id, e)
            return None

    def _parse_skill_markdown(self, content: str) -> dict[str, Any]:
        """
        解析 .skill 文件的三段式结构：
        1. YAML Frontmatter (Metadata)
        2. # System Prompt
        3. # Tools (JSON)
        """
        result = {
            "id": "unknown",
            "name": "Untitled Skill",
            "prompt": "",
            "tools": []
        }

        parts = content.split("---")
        if len(parts) < 3:
            raise ValueError("Invalid skill format: Missing frontmatter or delimiters")

        # 1. Parse Frontmatter
        metadata = yaml.safe_load(parts[1])
        result.update(metadata)

        body = parts[2]

        # 2. Extract System Prompt
        prompt_marker = "# System Prompt"
        tools_marker = "# Tools"

        if prompt_marker in body:
            start = body.find(prompt_marker) + len(prompt_marker)
            end = body.find(tools_marker) if tools_marker in body else len(body)
            result["prompt"] = body[start:end].strip()

        # 3. Extract Tools
        if tools_marker in body:
            start = body.find(tools_marker) + len(tools_marker)
            tools_json_str = body[start:].strip()
            # 简单的 JSON 块提取逻辑
            if tools_json_str:
                try:
                    tools_data = json.loads(tools_json_str)
                    result["tools"] = [tools_data] if isinstance(tools_data, dict) else tools_data
                except json.JSONDecodeError:
                    _log.warning("⚠️ [SkillLoader] Failed to parse tools JSON")

        return result
