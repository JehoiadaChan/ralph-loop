"""JSON 工具函数模块"""

from __future__ import annotations

import json
from pathlib import Path

from src.core.exceptions import ValidationError


def read_json(path: Path) -> dict:
    """
    读取并解析 JSON 文件

    Args:
        path: JSON 文件路径

    Returns:
        dict: 解析后的字典

    Raises:
        ValidationError: JSON 格式错误时抛出
    """
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ValidationError(f"invalid json in {path}: {exc}") from exc


def atomic_write_json(path: Path, data: dict) -> None:
    """
    原子写入 JSON 文件

    先写入临时文件，再通过 replace 替换原文件，保证写入的原子性
    即使在写入过程中断，也不会损坏原文件

    Args:
        path: 目标文件路径
        data: 要写入的数据字典
    """
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = path.with_name(path.name + ".tmp")
    tmp_path.write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    tmp_path.replace(path)
