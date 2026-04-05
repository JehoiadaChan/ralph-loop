"""状态相关模型"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from src.core.exceptions import ValidationError

# 统一的时间格式字符串
TIME_FORMAT = "%Y-%m-%d %H:%M:%S"


@dataclass
class TaskState:
    """
    任务状态类

    对应 task-state.json，记录全局运行状态
    """

    current_task_id: str | None  # 当前正在执行的任务 ID
    max_iterations: int  # 最大迭代次数
    iteration_count: int = 0  # 当前迭代次数
    updated_at: str | None = None  # 最后更新时间

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "TaskState":
        """
        从字典创建 TaskState 对象

        Args:
            data: 包含状态数据的字典

        Returns:
            TaskState: 创建的状态对象

        Raises:
            ValidationError: 验证失败时抛出
        """
        current_task_id = data.get("current_task_id")
        max_iterations = data.get("max_iterations", 10)
        iteration_count = data.get("iteration_count", 0)
        updated_at = data.get("updated_at")

        # 处理空字符串为 None
        if current_task_id is not None and not isinstance(current_task_id, str):
            raise ValidationError("task-state.current_task_id must be string or null")
        if isinstance(current_task_id, str) and not current_task_id.strip():
            current_task_id = None

        # 验证数值范围
        if not isinstance(max_iterations, int) or max_iterations <= 0:
            raise ValidationError(
                "task-state.max_iterations must be a positive integer"
            )
        if not isinstance(iteration_count, int) or iteration_count < 0:
            raise ValidationError(
                "task-state.iteration_count must be a non-negative integer"
            )

        _validate_time_string("task-state", "updated_at", updated_at)

        return cls(
            current_task_id=current_task_id,
            max_iterations=max_iterations,
            iteration_count=iteration_count,
            updated_at=updated_at,
        )

    def to_dict(self) -> dict[str, Any]:
        """将 TaskState 对象转换为字典"""
        return {
            "current_task_id": self.current_task_id,
            "max_iterations": self.max_iterations,
            "iteration_count": self.iteration_count,
            "updated_at": self.updated_at,
        }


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
