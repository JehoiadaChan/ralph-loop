"""配置相关模型"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass
class RunnerConfig:
    """
    运行器配置类

    封装所有运行时配置参数

    Attributes:
        task_file: 任务文件路径
        agent: AI 代理类型
        max_iterations: 最大迭代次数（None 表示使用默认值）
    """

    task_file: Path
    agent: str
    max_iterations: int | None = None

    @property
    def state_file(self) -> Path:
        """状态文件路径（与任务文件同目录）"""
        return self.task_file.parent / "task-state.json"

    @property
    def progress_file(self) -> Path:
        """进度文件路径（与任务文件同目录）"""
        return self.task_file.parent / "progress.md"
