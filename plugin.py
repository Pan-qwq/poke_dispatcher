"""Poke 调度器插件入口。

将戳一戳通知转为标准消息流入消息流，使 AI 能感知并回应戳一戳。
通过 ``PokeDispatcher`` 事件处理器实现，支持配置是否替换 QQ 自定义文案。
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from src.app.plugin_system.api.log_api import get_logger
from src.app.plugin_system.base import BasePlugin, register_plugin

from .config import PokeDispatcherConfig
from .event_handler import PokeDispatcher

if TYPE_CHECKING:
    pass

logger = get_logger("poke_dispatcher")


@register_plugin
class PokeDispatcherPlugin(BasePlugin):
    """戳一戳调度器插件。"""
    plugin_name: str = "poke_dispatcher"
    plugin_description: str = "将戳一戳通知转为标准消息流入消息流，使AI能感知并回应戳一戳"
    plugin_version: str = "1.0.0"
    configs: list[type] = [PokeDispatcherConfig]
    dependent_components: list[str] = []

    def __init__(self, config=None) -> None:
        super().__init__(config)

    async def on_enable(self) -> None:
        """插件启用。"""
        logger.info("poke_dispatcher 已启用")

    async def on_disable(self) -> None:
        """插件禁用。"""
        logger.info("poke_dispatcher 已禁用")

    def get_components(self) -> list[type]:
        """获取插件内所有组件类。"""
        return [PokeDispatcher]