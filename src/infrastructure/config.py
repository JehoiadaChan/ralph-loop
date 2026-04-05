from __future__ import annotations

import argparse
import logging
from pathlib import Path

from src.core.models import RunnerConfig

logger = logging.getLogger("ralph-loop")


class ConfigParser:
    """
    配置解析器

    负责命令行参数的解析和验证
    """

    SUPPORTED_AGENTS = {"codex", "cursor", "gemini", "claude"}
    DEFAULT_MAX_ITERATIONS = 10

    @staticmethod
    def parse() -> RunnerConfig:
        """
        解析命令行参数并创建配置对象

        Returns:
            RunnerConfig: 验证后的配置对象

        Raises:
            SystemExit: 参数验证失败时退出
        """
        parser = argparse.ArgumentParser(description="Ralph Loop Python runner")
        parser.add_argument("--task-file", required=True, help="任务文件路径")
        parser.add_argument(
            "--max-iterations", type=int, default=None, help="最大迭代次数"
        )
        parser.add_argument("--agent", default="codex", help="AI 代理类型")

        args = parser.parse_args()

        # 验证并返回配置
        return ConfigParser._validate(args)

    @staticmethod
    def _validate(args: argparse.Namespace) -> RunnerConfig:
        """
        验证参数并创建配置对象

        Args:
            args: 解析后的命令行参数

        Returns:
            RunnerConfig: 验证后的配置对象

        Raises:
            SystemExit: 验证失败时退出
        """
        task_file = Path(args.task_file)

        # 验证任务文件存在性
        if not task_file.exists():
            logger.error(f"任务文件不存在: {task_file}")
            raise SystemExit(1)

        # 验证 agent 类型
        if args.agent not in ConfigParser.SUPPORTED_AGENTS:
            logger.error(
                f"不支持的 agent: {args.agent}，支持的类型: {sorted(ConfigParser.SUPPORTED_AGENTS)}"
            )
            raise SystemExit(1)

        # 验证最大迭代次数
        if args.max_iterations is not None and args.max_iterations <= 0:
            logger.error(f"无效的最大迭代次数: {args.max_iterations}，必须为正整数")
            raise SystemExit(1)

        return RunnerConfig(
            task_file=task_file, agent=args.agent, max_iterations=args.max_iterations
        )
