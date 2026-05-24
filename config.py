"""poke_dispatcher 插件配置。"""
from __future__ import annotations

from src.app.plugin_system.base import BaseConfig, Field, SectionBase, config_section


class PokeDispatcherConfig(BaseConfig):
    """戳一戳调度器配置。"""
    config_name = "config"
    config_description = "戳一戳调度器配置"

    @config_section("poke")
    class PokeSection(SectionBase):
        """戳一戳配置。"""
        force_text: bool = Field(
            default=True,
            description="是否替换戳一戳文案为固定文本（QQ自定义文案如「晚安」易导致模型理解错误，开启后统一为固定格式）",
        )
        custom_text: str = Field(
            default="{user}戳了戳你",
            description="固定文本模板，{user} 自动替换为戳一戳用户的显示名称（群名片>昵称>QQ用户）",
        )
        self_id: str = Field(
            default="",
            description="Bot 的 QQ 号（可选）。配置后可区分「别人戳机器人」和「别人戳别人」：配置后只有针对机器人的戳一戳会用固定文本，否则都用原始文案；不配置时默认全部视为针对机器人",
        )

    poke: PokeSection = Field(default_factory=PokeSection)
