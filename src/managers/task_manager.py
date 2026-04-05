from __future__ import annotations

import logging
from pathlib import Path

from src.core.exceptions import ValidationError
from src.core.models import Task, TaskFile
from src.core.utils import atomic_write_json, read_json

logger = logging.getLogger("ralph-loop")


class TaskManager:
    """
    任务管理器

    专门负责任务文件（task.json）的生命周期管理：
    - 加载和解析任务文件
    - 更新任务状态（pending/running/done/failed）
    - 持久化任务文件

    职责边界：只管理任务数据，不管理运行状态
    """

    def __init__(self, task_file_path: Path):
        """
        初始化任务管理器

        Args:
            task_file_path: 任务文件路径 (task.json)
        """
        self.task_file_path = task_file_path
        self._task_file: TaskFile | None = None

    @property
    def task_file(self) -> TaskFile:
        """
        获取任务文件对象

        Returns:
            TaskFile: 任务文件对象

        Raises:
            RuntimeError: 如果任务文件未加载
        """
        if self._task_file is None:
            raise RuntimeError("任务文件未加载，请先调用 load()")
        return self._task_file

    def load(self) -> TaskFile:
        """
        加载并验证任务文件

        Returns:
            TaskFile: 加载的任务文件对象

        Raises:
            ValidationError: 文件不存在或格式错误时抛出
        """
        logger.debug(f"加载任务文件: {self.task_file_path}")

        # 检查文件是否存在
        if not self.task_file_path.exists():
            raise ValidationError(f"task file not found: {self.task_file_path}")

        # 读取并解析 JSON
        data = read_json(self.task_file_path)
        self._task_file = TaskFile.from_dict(data)
        return self._task_file

    def save(self) -> None:
        """
        保存任务文件
        """
        logger.debug(f"保存任务文件: {self.task_file_path}")
        atomic_write_json(self.task_file_path, self._task_file.to_dict())
        logger.debug("✓ 任务文件保存成功")

    def has_incomplete_tasks(self) -> bool:
        """
        检查是否存在未完成的任务

        Returns:
            bool: 如果存在 pending 或 running 状态的任务则返回 True
        """
        if self._task_file is None:
            raise RuntimeError("任务文件未加载，请先调用 load()")

        return any(
            task.status in ("pending", "running") for task in self._task_file.tasks
        )

    def mark_task_running(self, task: Task) -> None:
        """
        标记任务为运行中状态

        Args:
            task: 要标记的任务
        """
        from core.utils import now_string

        if self._task_file is None:
            raise RuntimeError("任务文件未加载，请先调用 load()")

        # 找到并更新任务
        for t in self._task_file.tasks:
            if t.id == task.id:
                t.status = "running"
                t.started_at = now_string()
                break

    def mark_task_completed(self, task: Task, success: bool) -> None:
        """
        标记任务为完成状态

        Args:
            task: 要标记的任务
            success: 是否成功
        """
        from core.utils import now_string

        if self._task_file is None:
            raise RuntimeError("任务文件未加载，请先调用 load()")

        # 找到并更新任务
        for t in self._task_file.tasks:
            if t.id == task.id:
                t.status = "done" if success else "failed"
                t.ended_at = now_string()
                break

    def pick_next_task(self) -> Task | None:
        """
        选择下一个待执行的任务

        Returns:
            Task | None: 下一个 pending 状态的任务，如果没有则返回 None
        """
        if self._task_file is None:
            raise RuntimeError("任务文件未加载，请先调用 load()")

        # 找到第一个 pending 状态的任务
        for task in self._task_file.tasks:
            if task.status == "pending":
                return task

        return None
