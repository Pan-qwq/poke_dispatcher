> ⚠️ **免责声明**：此插件由 AI 编写，请谨慎使用。

# poke_dispatcher — 戳一戳调度器

将 QQ 戳一戳（poke）通知转为标准消息流入 MoFox 消息流，使 AI 能感知并回应戳一戳。

## 解决的问题

MoFox 的 notice_injector 插件只将戳一戳作为上下文注入 prompt，不生成标准消息，导致：
- AI 无法主动回应戳一戳
- sub 命令无法匹配戳一戳事件
- 戳一戳只是一个"背景信息"，不是可交互的消息

此插件在 notice_injector 之前拦截戳一戳事件，填充 `processed` 字段，使其经 `MessageReceiver._handle_other` 转为标准 Message 进入 `ON_MESSAGE_RECEIVED` 事件链。

## 实现流程

```
NapCat 戳一戳
  ↓
NoticeHandler (生成信封，message_type="notice", extra.notice_type="poke")
  ↓
MessageReceiver._handle_other() → ON_RECEIVED_OTHER_MESSAGE 事件
  ↓
[此插件] PokeDispatcher.execute()   weight=30（优先执行）
  ├─ 检测 message_type="notice" + notice_type="poke"
  ├─ 根据配置生成 processed 文本
  │   ├─ force_text=true  → custom_text 模板（默认"{user}戳了戳你"）
  │   └─ force_text=false → 使用 QQ 原始文案 text_description
  └─ params["processed"] = 最终文本
  ↓
[原有] NoticeCollector.execute()    weight=20（后执行，仍存入 NoticeStore）
  ↓
_handle_other() 检查 processed!=""
  → 构建简化 Message
  → 触发 ON_MESSAGE_RECEIVED
  ↓
AI 感知戳一戳 → 可触发 sub 命令 → 可回复
```

## 配置项

| 配置路径 | 类型 | 默认值 | 说明 |
|----------|------|--------|------|
| `poke.force_text` | bool | `true` | 是否将 QQ 自定义文案替换为固定文本（QQ 自定义「晚安」等文案易使模型理解错误） |
| `poke.custom_text` | str | `{user}戳了戳你` | 固定文本模板，`{user}` 自动替换为用户显示名称（群名片>昵称>QQ用户） |
| `poke.self_id` | str | `""` | **Bot 的 QQ 号**（可选）。配置后能区分「别人戳机器人」和「别人戳别人」——只有戳机器人时用固定文本，戳别人时保留原始文案。不配置时默认全部视为戳机器人 |

### 行为说明

- **`self_id` 未配置**（默认）：所有戳一戳都按"针对机器人"处理，`force_text=true` 时统一为 `"{user}戳了戳你"`
- **`self_id` 已配置**：通过 `extra.target_id` 与 `self_id` 比对
  - `target_id == self_id` → 别人戳机器人 → 走 `custom_text` 固定模板
  - `target_id != self_id` → 别人戳别人（如 A 戳 B）→ 使用 QQ 原始文案 `text_description`（如 "A戳了戳B"）

配置示例（`config/plugins/poke_dispatcher/config.toml`）：

```toml
[poke]
force_text = true
custom_text = "{user}戳了戳你"
```

## 注意事项

- 需要使用 `notice_injector` 的 `NoticeCollector` 权重（20），本插件权重设为 30 优先执行
- 设置 `processed` 后，`NoticeCollector` 仍正常存储通知，用于 prompt 上下文注入，两者不冲突
- 该插件仅处理 `notice_type == "poke"` 的戳一戳事件，不影响其他通知类型
- 防抖逻辑由 `napcat_adapter` 的 `NoticeHandler` 处理（默认 2 秒间隔）

## 项目结构

```
poke_dispatcher/
├── __init__.py        # 模块标记
├── plugin.py          # 插件入口（注册 PokeDispatcherPlugin）
├── config.py          # 配置类（PokeDispatcherConfig）
├── event_handler.py   # 事件处理器（PokeDispatcher）
├── manifest.json      # 插件清单
└── README.md          # 本文件
```

## 许可证

GPL-3.0 © MoFox Team
