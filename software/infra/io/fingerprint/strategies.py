from __future__ import annotations

from typing import Callable

SpanStrategy = Callable[[int], list[tuple[int, int]]]

DEFAULT_WINDOW = 1024 * 1024  # 单窗口 1 MiB，单文件总预算恒定不超过 3 MiB


def fixed_budget_spans(size: int, window: int = DEFAULT_WINDOW) -> list[tuple[int, int]]:
    """唯一身份区间策略：不大于 3*window 自动覆盖 100% 字节，大文件取头/中/尾。"""
    if window <= 0:
        raise ValueError(f"window must be positive: {window}")
    if size <= window * 3:
        return [(0, size)]
    return [
        (0, window),
        ((size - window) // 2, window),
        (size - window, window),
    ]


def full_spans(size: int) -> list[tuple[int, int]]:
    """全量完整性区间策略：覆盖全部字节。"""
    return [(0, size)]


def select_indices(total: int, limit: int | None) -> set[int]:
    """目录数据文件抽样索引：limit 为 None 或不超限时全选，否则均匀覆盖首/中/尾。"""
    if limit is None or total <= limit:
        return set(range(total))
    if limit <= 0:
        return set()
    if limit == 1:
        return {0}
    step = (total - 1) / (limit - 1)
    return {round(k * step) for k in range(limit)}
