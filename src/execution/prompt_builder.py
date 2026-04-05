from __future__ import annotations

from pathlib import Path

from src.core.models import Task


class PromptBuilder:
    """
    提示词构建器

    负责构建发送给 AI 代理的提示词
    """

    def __init__(
        self, task: Task, task_file: Path, state_file: Path, progress_file: Path
    ):
        """
        初始化提示词构建器

        Args:
            task: 当前任务
            task_file: 任务文件路径
            state_file: 状态文件路径
            progress_file: 进度文件路径
        """
        self.task = task
        self.task_file = task_file
        self.state_file = state_file
        self.progress_file = progress_file

    def build(self) -> str:
        """
        构建完整的提示词

        Returns:
            str: 完整的提示词字符串

        Raises:
            FileNotFoundError: 提示词模板不存在时抛出
        """
        template = self._load_template()
        task_info = self._build_task_info()

        return f"{template}\n\n{self._build_context()}\n\n{task_info}"

    def _load_template(self) -> str:
        """加载提示词模板"""
        # 从项目根目录读取 prompt.md
        template_path = Path(__file__).resolve().parent.parent / "prompt.md"

        if not template_path.exists():
            raise FileNotFoundError(f"提示词模板不存在: {template_path}")

        return template_path.read_text(encoding="utf-8")

    def _build_task_info(self) -> str:
        """构建任务信息块"""
        return (
            f"任务 ID: {self.task.id}\n"
            f"任务标题: {self.task.title}\n"
            f"任务描述: {self.task.description or '无'}\n"
            f"任务状态: {self.task.status}\n"
        )

    def _build_context(self) -> str:
        """构建运行时上下文"""
        return (
            f"任务文件: {self.task_file}\n"
            f"状态文件: {self.state_file}\n"
            f"进度文件: {self.progress_file}\n\n"
            "当前任务（来自 task.json）:"
        )
