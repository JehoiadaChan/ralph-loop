from __future__ import annotations

import logging
import subprocess
from pathlib import Path

from src.core.models import ExecutionResult, Task
from src.execution.agent_executor import AgentExecutor
from src.execution.prompt_builder import PromptBuilder

logger = logging.getLogger("ralph-loop")


class TaskExecutor:
    """
    任务执行器

    协调提示词构建和代理执行，返回标准化的执行结果
    """

    def __init__(self, agent: str):
        """
        初始化任务执行器

        Args:
            agent: AI 代理类型
        """
        self.agent = agent

    def execute(
        self, task: Task, task_file: Path, state_file: Path, progress_file: Path
    ) -> ExecutionResult:
        """
        执行单个任务

        Args:
            task: 要执行的任务
            task_file: 任务文件路径
            state_file: 状态文件路径
            progress_file: 进度文件路径

        Returns:
            ExecutionResult: 执行结果
        """
        # 构建提示词
        prompt_builder = PromptBuilder(task, task_file, state_file, progress_file)
        prompt = prompt_builder.build()

        # 打印提示词（便于调试）
        self._log_prompt(prompt)

        # 执行代理命令
        result = AgentExecutor.execute(self.agent, prompt)

        # 解析并返回结果
        return self._parse_result(result)

    def _log_prompt(self, prompt: str) -> None:
        """记录提示词内容"""
        logger.info("=" * 60)
        logger.info("发送给 AI 的提示词:")
        logger.info("=" * 60)
        logger.info(prompt)
        logger.info("=" * 60)

    def _parse_result(
        self, completed: subprocess.CompletedProcess[str]
    ) -> ExecutionResult:
        """
        解析命令执行结果

        Args:
            completed: 命令执行结果

        Returns:
            ExecutionResult: 标准化的执行结果
        """
        success = completed.returncode == 0
        summary = (
            completed.stdout.strip()
            if completed.stdout.strip()
            else completed.stderr.strip()
        )

        if not summary:
            summary = f"executor exited with code {completed.returncode}"

        if not success:
            error_msg = f"executor failed with exit code {completed.returncode}"
            logger.warning(f"⚠ {error_msg}")

        return ExecutionResult(
            success=success,
            summary=summary,
        )


def execute_task(
    task: Task, agent: str, task_file: Path, state_file: Path, progress_file: Path
) -> ExecutionResult:
    """
    执行任务的便捷函数

    Args:
        task: 要执行的任务
        agent: AI 代理类型
        task_file: 任务文件路径
        state_file: 状态文件路径
        progress_file: 进度文件路径

    Returns:
        ExecutionResult: 执行结果
    """
    executor = TaskExecutor(agent)
    return executor.execute(task, task_file, state_file, progress_file)
