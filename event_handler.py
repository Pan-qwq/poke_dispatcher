"""Poke 调度器事件处理器。

订阅 ``ON_RECEIVED_OTHER_MESSAGE`` 事件，识别 ``notice_type == "poke"``
的戳一戳通知，根据配置生成 processed 文本，使 ``MessageReceiver._handle_other``
将该信封转为标准 Message 流入消息流。

权重 30（高于 notice_injector 的 20），优先执行以确保 processed 已填充。
"""

from __future__ import annotations

from typing import Any

from src.app.plugin_system.api.log_api import get_logger
from src.core.components.base import BaseEventHandler
from src.core.components.types import EventType
from src.kernel.event import EventDecision

logger = get_logger("poke_dispatcher")


class PokeDispatcher(BaseEventHandler):
    """Poke 调度器。

    将戳一戳通知转为标准消息。比 ``NoticeCollector``（weight=20）更高的权重
    确保本处理器先执行，填充 ``params["processed"]`` 后再由后续处理器存储。

    Attributes:
        handler_name: 处理器名称
        handler_description: 处理器描述
        weight: 执行权重（30，高于 NoticeCollector 的 20）
        intercept_message: 不拦截，允许后续处理器继续处理
        init_subscribe: 订阅 ``ON_RECEIVED_OTHER_MESSAGE`` 事件
    """

    handler_name = "poke_dispatcher"
    handler_description = "将戳一戳通知转为标准消息流入消息流，使AI能感知并回应"
    weight = 30
    intercept_message = False
    init_subscribe = [EventType.ON_RECEIVED_OTHER_MESSAGE]

    async def execute(
        self, event_name: str, params: dict[str, Any]
    ) -> tuple[EventDecision, dict[str, Any]]:
        """处理 ``ON_RECEIVED_OTHER_MESSAGE`` 事件。

        Args:
            event_name: 触发本处理器的事件名称
            params: 事件参数字典，包含 ``raw``（原始 envelope）和 ``processed``

        Returns:
            tuple[EventDecision, dict[str, Any]]:
                始终返回 ``(EventDecision.SUCCESS, params)``，放行后续处理器
        """
        if not params:
            return EventDecision.SUCCESS, params

        raw_envelope: dict[str, Any] = params.get("raw", {})
        msg_info: dict[str, Any] = raw_envelope.get("message_info", {})

        # 仅处理 notice 类型的消息
        if msg_info.get("message_type") != "notice":
            return EventDecision.SUCCESS, params

        extra: dict[str, Any] = msg_info.get("extra") or {}

        # 仅处理戳一戳通知
        if not extra.get("is_notice") or extra.get("notice_type") != "poke":
            return EventDecision.SUCCESS, params

        # 获取用户显示名称（群名片 > 昵称 > 默认值）
        user_info = msg_info.get("user_info") or {}
        user_name = (
            user_info.get("user_cardname")
            or user_info.get("user_nickname")
            or "QQ用户"
        )

        # 读取插件配置
        config = getattr(self.plugin, "config", None)
        force_text = True
        custom_text = "{user}戳了戳你"
        self_id = ""

        if config is not None and hasattr(config, "poke"):
            poke_config = config.poke
            force_text = getattr(poke_config, "force_text", True)
            custom_text = getattr(poke_config, "custom_text", "{user}戳了戳你")
            self_id = getattr(poke_config, "self_id", "") or ""

        # 判断是否为针对机器人的戳一戳
        # 当配置了 self_id 时，通过 extra.target_id 判断：
        #   target_id == self_id → 别人戳机器人，可用固定文本
        #   target_id != self_id → 别人戳别人，用原始文案
        # 未配置 self_id 时，默认全部视为针对机器人，保持向后兼容
        target_id = extra.get("target_id")
        is_self_poke = True  # 默认视为针对机器人
        if self_id and target_id is not None:
            is_self_poke = str(target_id) == str(self_id)

        # 生成 processed 文本
        if force_text and is_self_poke:
            processed = custom_text.replace("{user}", user_name)
        else:
            processed = extra.get("text_description", "")

        if not processed:
            logger.debug("戳一戳 processed 文本为空，跳过")
            return EventDecision.SUCCESS, params

        params["processed"] = processed
        logger.info(
            f"戳一戳已转为消息: stream_id={msg_info.get('stream_id', '?')[:8] if msg_info.get('stream_id') else '?'}..., "
            f"user={user_name}, text={processed}"
        )

        return EventDecision.SUCCESS, params
