"""工具函数模块"""

from datetime import datetime

# 统一的时间格式字符串
TIME_FORMAT = "%Y-%m-%d %H:%M:%S"


def now_string() -> str:
    """
    生成当前时间的字符串表示

    使用统一的 TIME_FORMAT 格式

    Returns:
        str: 格式化的时间字符串 (YYYY-MM-DD HH:mm:ss)
    """
    return datetime.now().strftime(TIME_FORMAT)
