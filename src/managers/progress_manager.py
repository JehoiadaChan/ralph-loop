from __future__ import annotations

import logging
from pathlib import Path

from src.core.models import Task
from src.core.utils import now_string

logger = logging.getLogger("ralph-loop")


class ProgressManager:
    """
    进度管理器

    专门负责进度文件（progress.md）的生命周期管理：
    - 初始化进度文件
    - 追加任务执行记录
    - 格式化进度内容

    职责边界：只管理进度数据，不管理任务或状态
    """

    def __init__(self, progress_file_path: Path):
        """
        初始化进度管理器

        Args:
            progress_file_path: 进度文件路径 (progress.md)
        """
        self.progress_file_path = progress_file_path

    def ensure_progress_file(self) -> None:
        """
        确保进度文件存在

        如果 progress.md 不存在，则创建并写入标题
        """
        if self.progress_file_path.exists():
            logger.debug(f"进度文件已存在: {self.progress_file_path}")
            return

        logger.info(f"创建进度文件: {self.progress_file_path}")
        self.progress_file_path.parent.mkdir(parents=True, exist_ok=True)
        self.progress_file_path.write_text("# Task Progress\n\n", encoding="utf-8")

    def append_progress(
        self,
        task: Task,
        implementation: str,
    ) -> None:
        """
        追加任务执行进度到进度文件

        每个任务的执行结果会以 Markdown 格式追加到文件末尾

        Args:
            task: 已完成的任务
            implementation: 实现内容摘要
        """
        # 确保文件存在
        self.ensure_progress_file()

        # 构建进度记录
        lines: list[str] = []
        lines.append(f"## [{now_string()}] {task.id} - {task.title}\n")
        lines.append("\n")
        lines.append("### 实现内容\n")
        lines.append("\n")
        lines.append((implementation.strip() or "- 无") + "\n")
        lines.append("\n")

        # 追加到文件
        with self.progress_file_path.open("a", encoding="utf-8") as f:
            f.writelines(lines)
