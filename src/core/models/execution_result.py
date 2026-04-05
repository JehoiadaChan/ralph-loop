"""执行结果相关模型"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class ExecutionResult:
    """
    执行结果数据类

    封装任务执行的标准化结果

    Attributes:
        success: 是否成功
        summary: 执行摘要
    """

    success: bool
    summary: str
