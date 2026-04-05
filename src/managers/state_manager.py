from __future__ import annotations

import logging
from pathlib import Path

from src.core.models import TaskState
from src.core.utils import atomic_write_json, now_string, read_json

logger = logging.getLogger("ralph-loop")


class StateManager:
    """
    状态管理器

    专门负责运行状态（task-state.json）的生命周期管理：
    - 加载和初始化状态
    - 更新迭代计数
    - 跟踪当前执行的任务
    - 持久化状态文件

    职责边界：只管理运行状态，不管理任务数据
    """

    def __init__(self, state_file_path: Path, default_max_iterations: int = 10):
        """
        初始化状态管理器

        Args:
            state_file_path: 状态文件路径 (task-state.json)
            default_max_iterations: 默认最大迭代次数
        """
        self.state_file_path = state_file_path
        self.default_max_iterations = default_max_iterations
        self._state: TaskState | None = None

    @property
    def state(self) -> TaskState:
        """
        获取状态对象

        Returns:
            TaskState: 状态对象

        Raises:
            RuntimeError: 如果状态未加载
        """
        if self._state is None:
            raise RuntimeError("状态未加载，请先调用 load()")
        return self._state

    def load(self) -> TaskState:
        """
        加载或初始化状态

        如果状态文件不存在，则创建新的状态对象

        Returns:
            TaskState: 加载的状态对象
        """
        logger.debug(f"加载状态文件: {self.state_file_path}")

        if not self.state_file_path.exists():
            self._state = TaskState(
                current_task_id=None,
                max_iterations=self.default_max_iterations,
                iteration_count=0,
                updated_at=now_string(),
            )
            logger.debug("状态文件不存在，创建新的状态对象")
        else:
            data = read_json(self.state_file_path)
            self._state = TaskState.from_dict(data)
            logger.debug("状态文件已存在，加载状态对象")

        return self._state

    def save(self) -> None:
        """
        保存状态对象到状态文件
        """
        logger.debug(f"保存状态文件: {self.state_file_path}")
        atomic_write_json(self.state_file_path, self.state.to_dict())

    def increment_iteration(self) -> None:
        """增加迭代计数"""
        if self._state is None:
            raise RuntimeError("状态未加载")

        self._state.iteration_count += 1

    def update_timestamp(self) -> None:
        """更新最后更新时间戳"""
        if self._state is None:
            raise RuntimeError("状态未加载")

        self._state.updated_at = now_string()

    def update_max_iterations(self, max_iterations: int) -> None:
        """
        更新最大迭代次数

        Args:
            max_iterations: 新的最大迭代次数
        """
        if self._state is None:
            raise RuntimeError("状态未加载")

        self._state.max_iterations = max_iterations

    def set_current_task(self, task_id: str | None) -> None:
        """
        设置当前正在执行的任务 ID

        Args:
            task_id: 任务 ID，None 表示没有正在执行的任务
        """
        if self._state is None:
            raise RuntimeError("状态未加载")

        self._state.current_task_id = task_id

    def persist(self) -> None:
        """持久化状态到文件（别名方法，与 save 相同）"""
        self.save()

    def has_reached_max_iterations(self) -> bool:
        """
        检查是否达到最大迭代次数

        Returns:
            bool: 如果当前迭代次数 >= 最大迭代次数则返回 True
        """
        if self._state is None:
            raise RuntimeError("状态未加载")

        return self._state.iteration_count >= self._state.max_iterations
