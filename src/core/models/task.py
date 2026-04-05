"""任务相关模型"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from src.core.exceptions import ValidationError

# 允许的任务状态集合
ALLOWED_STATUS = {"pending", "running", "done", "failed", "skipped"}
# 统一的时间格式字符串
TIME_FORMAT = "%Y-%m-%d %H:%M:%S"


@dataclass
class Task:
    """
    任务实体类

    对应 task.json 中的单个任务对象
    """

    id: str  # 任务唯一标识
    title: str  # 任务标题
    description: str  # 任务描述
    status: str  # 任务状态 (pending/running/done/failed/skipped)
    started_at: str | None = None  # 开始时间
    ended_at: str | None = None  # 结束时间

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Task":
        """
        从字典创建 Task 对象

        会验证所有必需字段的合法性

        Args:
            data: 包含任务数据的字典

        Returns:
            Task: 创建的任务对象

        Raises:
            ValidationError: 字段验证失败时抛出
        """
        task_id = data.get("id")
        title = data.get("title")
        description = data.get("description", "")
        status = data.get("status")
        started_at = data.get("started_at")
        ended_at = data.get("ended_at")

        # 验证必需字段
        if not isinstance(task_id, str) or not task_id.strip():
            raise ValidationError("Task.id is required and must be a non-empty string")
        if not isinstance(title, str) or not title.strip():
            raise ValidationError(
                f"Task[{task_id}].title is required and must be a non-empty string"
            )
        if not isinstance(description, str):
            raise ValidationError(
                f"Task[{task_id}].description must be a string when provided"
            )
        if status not in ALLOWED_STATUS:
            raise ValidationError(
                f"Task[{task_id}].status must be one of {sorted(ALLOWED_STATUS)}, got {status!r}"
            )

        # 验证时间格式
        _validate_time_string(task_id, "started_at", started_at)
        _validate_time_string(task_id, "ended_at", ended_at)

        return cls(
            id=task_id,
            title=title,
            description=description,
            status=status,
            started_at=started_at,
            ended_at=ended_at,
        )

    def to_dict(self) -> dict[str, Any]:
        """将 Task 对象转换为字典"""
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "status": self.status,
            "started_at": self.started_at,
            "ended_at": self.ended_at,
        }


@dataclass
class TaskFile:
    """
    任务文件类

    对应 task.json 的顶层结构，包含任务列表
    """

    tasks: list[Task]  # 任务列表

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "TaskFile":
        """
        从字典创建 TaskFile 对象

        会验证任务数组的存在性和任务 ID 的唯一性

        Args:
            data: 包含任务文件数据的字典

        Returns:
            TaskFile: 创建的任务文件对象

        Raises:
            ValidationError: 验证失败时抛出
        """
        tasks_data = data.get("tasks")
        if not isinstance(tasks_data, list):
            raise ValidationError("task.json must contain 'tasks' as an array")

        tasks = [Task.from_dict(item) for item in tasks_data]

        # 验证任务 ID 唯一性
        seen: set[str] = set()
        for task in tasks:
            if task.id in seen:
                raise ValidationError(f"Duplicate task id found: {task.id}")
            seen.add(task.id)

        return cls(tasks=tasks)

    def to_dict(self) -> dict[str, Any]:
        """将 TaskFile 对象转换为字典"""
        return {"tasks": [task.to_dict() for task in self.tasks]}


def _validate_time_string(owner: str, field: str, value: Any) -> None:
    """
    验证时间字符串格式

    Args:
        owner: 字段所属对象名称
        field: 字段名称
        value: 要验证的值

    Raises:
        ValidationError: 格式不正确时抛出
    """
    from datetime import datetime

    if value is None:
        return
    if not isinstance(value, str):
        raise ValidationError(
            f"{owner}.{field} must be a string with format YYYY-MM-DD HH:mm:ss"
        )
    try:
        datetime.strptime(value, TIME_FORMAT)
    except ValueError as exc:
        raise ValidationError(
            f"{owner}.{field} must match format YYYY-MM-DD HH:mm:ss"
        ) from exc
