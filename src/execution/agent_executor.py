from __future__ import annotations

import subprocess


class AgentExecutor:
    """
    AI 代理执行器

    负责调用不同的 AI 代理命令
    """

    @staticmethod
    def execute(agent: str, prompt: str) -> subprocess.CompletedProcess[str]:
        """
        执行 AI 代理命令

        Args:
            agent: AI 代理类型 (codex/cursor/gemini/claude)
            prompt: 提示词内容

        Returns:
            subprocess.CompletedProcess: 命令执行结果
        """
        cmd = AgentExecutor._build_command(agent, prompt)
        return subprocess.run(
            cmd,
            input=prompt if AgentExecutor._needs_stdin(agent) else None,
            text=True,
            capture_output=True,
            shell=False,
        )

    @staticmethod
    def _build_command(agent: str, prompt: str) -> list[str]:
        """根据 agent 类型构建命令"""
        if agent == "cursor":
            return ["cursor-agent", "-f", "-p"]
        elif agent == "gemini":
            return ["gemini", "--no-sandbox", "--approval-mode", "yolo", prompt]
        elif agent == "claude":
            return ["claude", "-p", "--dangerously-skip-permissions"]
        else:
            # 默认使用 codex
            return ["codex", "exec", "--sandbox", "danger-full-access", "-"]

    @staticmethod
    def _needs_stdin(agent: str) -> bool:
        """判断是否需要通过 stdin 传递提示词"""
        return agent in ("codex", "cursor", "claude")
