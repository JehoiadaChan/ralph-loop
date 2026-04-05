from __future__ import annotations

import logging
from pathlib import Path

from src.core.models import Task
from src.managers.progress_manager import ProgressManager
from src.managers.state_manager import StateManager
from src.managers.task_manager import TaskManager

logger = logging.getLogger("ralph-loop")


class WorkspaceManager:
    """
    工作空间管理器（协调器）

    协调 TaskManager、StateManager 和 ProgressManager，提供统一的工作空间操作接口：
    - 初始化任务、状态和进度
    - 管理任务执行的生命周期
    - 记录进度日志

    职责边界：协调各组件的交互，不直接管理数据
    """

    def __init__(
        self, task_file_path: Path, state_file_path: Path, progress_file_path: Path
    ):
        """
        初始化工作空间管理器

        Args:
            task_file_path: 任务文件路径
            state_file_path: 状态文件路径
            progress_file_path: 进度文件路径
        """
        # 保存路径
        self.task_file_path = task_file_path
        self.state_file_path = state_file_path
        self.progress_file_path = progress_file_path

        # 委托给专门的组件
        self.task_manager = TaskManager(task_file_path)
        self.state_manager = StateManager(state_file_path)
        self.progress_manager = ProgressManager(progress_file_path)

    def initialize(self):
        """
        初始化工作空间：加载任务、状态并确保进度文件就绪

        Returns:
            tuple: (TaskFile, TaskState) 任务和状态对象
        """
        logger.info("初始化工作空间...")

        # 加载任务文件
        task_file = self.task_manager.load()

        # 加载或初始化状态
        state = self.state_manager.load()

        # 确保进度文件存在
        self.progress_manager.ensure_progress_file()

        logger.info("✓ 工作空间初始化完成")
        return task_file, state

    def update_max_iterations(self, max_iterations: int) -> None:
        """
        更新最大迭代次数

        Args:
            max_iterations: 新的最大迭代次数
        """
        self.state_manager.update_max_iterations(max_iterations)
        self.state_manager.persist()

    def save_initial_state(self) -> None:
        """保存初始状态（在开始执行前）"""
        self.state_manager.update_timestamp()
        self.state_manager.save()

    def mark_task_running(self, task: Task) -> None:
        """
        标记任务为运行中状态并持久化

        Args:
            task: 要标记的任务
        """
        # 更新任务状态
        self.task_manager.mark_task_running(task)

        # 更新状态中的当前任务 ID
        self.state_manager.set_current_task(task.id)

        # 持久化
        self.task_manager.save()
        self.state_manager.persist()

    def complete_task(
        self,
        task: Task,
        success: bool,
        summary: str,
    ) -> None:
        """
        完成任务并保存结果

        Args:
            task: 完成的任务
            success: 是否成功
            summary: 执行摘要
        """
        # 更新任务状态
        self.task_manager.mark_task_completed(task, success)

        # 更新状态：清除当前任务，增加迭代计数
        self.state_manager.set_current_task(None)
        self.state_manager.increment_iteration()

        # 持久化
        self.task_manager.save()
        self.state_manager.persist()

    def fail_task_with_exception(self, task: Task, exception: Exception) -> None:
        """
        因异常而标记任务失败

        Args:
            task: 失败的任务
            exception: 引发的异常
        """
        self.complete_task(
            task=task,
            success=False,
            summary=f"Executor exception: {exception}",
        )

    # 委托方法：提供便捷的访问接口
    @property
    def state(self):
        """获取当前状态"""
        return self.state_manager.state

    @property
    def has_incomplete_tasks(self) -> bool:
        """检查是否有未完成的任务"""
        return self.task_manager.has_incomplete_tasks

    @property
    def has_reached_max_iterations(self) -> bool:
        """检查是否达到最大迭代次数"""
        return self.state_manager.has_reached_max_iterations
