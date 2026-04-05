from __future__ import annotations

import sys
from pathlib import Path

# 添加项目根目录到路径（支持从任何位置运行）
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

import logging

from src.core.exceptions import ValidationError
from src.core.models import RunnerConfig
from src.execution.task_executor import execute_task
from src.infrastructure.config import ConfigParser
from src.infrastructure.workspace import WorkspaceManager

# 配置全局日志
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger("ralph-loop")

# 退出码定义
EXIT_OK = 0  # 正常结束
EXIT_VALIDATION_FAILED = 1  # 参数或协议校验失败
EXIT_MAX_ITERATIONS_REACHED = 2  # 达到最大迭代次数仍有未完成任务
EXIT_EXECUTOR_EXCEPTION = 3  # 执行器异常


class RalphLoopRunner:
    """
    Ralph Loop 主运行器

    负责协调任务执行的完整生命周期：
    1. 配置解析和验证
    2. 工作空间初始化
    3. 任务选择和执行
    4. 状态管理和持久化
    """

    def __init__(self, config: RunnerConfig):
        """
        初始化运行器

        Args:
            config: 运行配置
        """
        self.config = config
        self.workspace = WorkspaceManager(
            task_file_path=config.task_file,
            state_file_path=config.state_file,
            progress_file_path=config.progress_file,
        )

    def run(self) -> int:
        """
        执行主循环

        Returns:
            int: 退出码
        """
        try:
            # 初始化工作空间
            self.workspace.initialize()

            # 更新配置（如果指定了最大迭代次数）
            if self.config.max_iterations is not None:
                self.workspace.update_max_iterations(self.config.max_iterations)

            # 保存初始状态
            self.workspace.save_initial_state()

            # 记录启动信息
            logger.info(f"启动 Ralph Loop | Agent: {self.config.agent}")

            # 主循环
            return self._main_loop()

        except ValidationError as exc:
            logger.error(f"验证失败: {exc}")
            print(f"[error] {exc}", file=sys.stderr)
            return EXIT_VALIDATION_FAILED
        except Exception as exc:
            logger.error(f"未预期的错误: {exc}", exc_info=True)
            return EXIT_EXECUTOR_EXCEPTION

    def _main_loop(self) -> int:
        """
        主执行循环

        持续选择并执行任务，直到：
        - 所有任务完成
        - 达到最大迭代次数
        - 发生异常

        Returns:
            int: 退出码
        """
        while True:
            # 检查是否所有任务都已完成
            if not self.workspace.has_incomplete_tasks:
                logger.info("✓ 所有任务已完成")
                print("All tasks completed.")
                return EXIT_OK

            # 检查是否达到最大迭代次数
            if self.workspace.has_reached_max_iterations:
                logger.warning(
                    f"⚠ 达到最大迭代次数 ({self.workspace.state.max_iterations})，仍有未完成任务"
                )
                print(
                    f"Reached max iterations ({self.workspace.state.max_iterations}) with incomplete tasks remaining.",
                    file=sys.stderr,
                )
                return EXIT_MAX_ITERATIONS_REACHED

            # 选择下一个任务
            task = self.workspace.task_manager.pick_next_task()
            if task is None:
                logger.info("没有找到可运行的任务")
                print("No runnable task found.")
                return EXIT_OK

            # 执行单个任务
            exit_code = self._execute_single_task(task)
            if exit_code != EXIT_OK:
                return exit_code

    def _execute_single_task(self, task) -> int:
        """
        执行单个任务

        Args:
            task: 要执行的任务

        Returns:
            int: 退出码（EXIT_OK 表示可以继续，其他值表示需要终止）
        """
        logger.info(
            f"▶ 第 {self.workspace.state.iteration_count + 1} 次迭代: 执行任务 [{task.id}] {task.title}"
        )

        # 标记任务为运行中并持久化
        self.workspace.mark_task_running(task)

        print(
            f"Iteration {self.workspace.state.iteration_count + 1}: running {task.id} - {task.title}"
        )

        try:
            # 执行任务
            result = execute_task(
                task=task,
                agent=self.config.agent,
                task_file=self.workspace.task_manager.task_file_path,
                state_file=self.workspace.state_manager.state_file_path,
                progress_file=self.workspace.progress_file_path,
            )

            # 记录执行结果
            status = "✓ 成功" if result.success else "✗ 失败"
            logger.info(f"{status} | 任务: {task.id}")

            # 完成任务并保存结果
            self.workspace.complete_task(
                task=task,
                success=result.success,
                summary=result.summary,
            )

            return EXIT_OK

        except Exception as exc:
            # 执行器异常处理
            logger.error(f"✗ 执行器异常: {exc}")
            self.workspace.fail_task_with_exception(task, exc)
            print(f"[error] executor exception: {exc}", file=sys.stderr)
            return EXIT_EXECUTOR_EXCEPTION


def main() -> int:
    """
    主入口函数

    Returns:
        int: 退出码
    """
    # 解析配置
    config = ConfigParser.parse()

    # 创建并运行运行器
    runner = RalphLoopRunner(config)
    return runner.run()


if __name__ == "__main__":
    raise SystemExit(main())
