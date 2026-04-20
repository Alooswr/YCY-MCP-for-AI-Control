# YCY-MCP for AI Control

通过 MCP (Model Context Protocol) 协议，让 AI（Claude 或其他大模型）直接通过蓝牙控制役次元 (YCY/YOKONEX) 电刺激设备。

## 功能

- BLE 直连役次元设备，无需 App 中转
- 暴露 8 个 MCP 工具，AI 可直接调用
- 支持 Claude Desktop 开箱即用
- 预留 HTTP 接口，方便接入其他 AI 平台

## 依赖

- Python 3.8+
- 蓝牙适配器（支持 BLE）
- [PyDGLab-WS-for-YCY](https://github.com/Aloowsr/PyDGLab-WS-for-YCY)（役次元设备库）

## 安装

```bash
# 1. 克隆本仓库
git clone https://github.com/Aloowsr/YCY-MCP-for-AI-Control.git
cd YCY-MCP-for-AI-Control

# 2. 安装役次元设备库
pip install git+https://github.com/YCY-YOKONEX/PyDGLab-WS-for-YCY.git
# 或本地安装（如果已克隆）：
# pip install -e ../PyDGLab-WS-for-YCY

# 3. 安装其他依赖
pip install "mcp[cli]" bleak
```

## 使用

### 调试模式（推荐先用这个验证）

```bash
mcp dev server.py
```

浏览器打开 MCP Inspector，可以手动调用每个工具测试，无需连接 Claude。

### 接入 Claude Desktop

在 Claude Desktop 配置文件中添加：

**Windows**：`%APPDATA%\Claude\claude_desktop_config.json`  
**macOS**：`~/Library/Application Support/Claude/claude_desktop_config.json`

```json
{
  "mcpServers": {
    "ycy-device": {
      "command": "python",
      "args": ["C:/path/to/YCY-MCP-for-AI-Control/server.py"]
    }
  }
}
```

重启 Claude Desktop 后，直接用自然语言控制设备，例如：

> "帮我扫描附近的役次元设备，连接后把 A 通道强度设为 30"

### 接入其他 AI 平台

修改 `server.py` 最后一行：

```python
# 改为 HTTP 模式，任意 AI 平台通过 http://localhost:8000/mcp 接入
mcp.run(transport="streamable-http")
```

## MCP 工具列表

| 工具 | 参数 | 说明 |
|------|------|------|
| `scan_devices` | `timeout` (默认 5s) | 扫描附近役次元设备 |
| `connect_device` | `address` | 连接指定蓝牙地址的设备 |
| `disconnect_device` | — | 断开当前连接 |
| `set_strength` | `channel` (A/B), `value` (0-100) | 设置通道强度 |
| `set_mode` | `channel` (A/B/AB), `mode` (1-16) | 切换预设波形模式 |
| `stop_all` | — | 立即停止所有输出 |
| `get_battery` | — | 查询电池电量 |
| `get_status` | `channel` (A/B) | 查询通道状态 |

## 文件结构

```
YCY-MCP-for-AI-Control/
├── server.py          # MCP Server 主入口（工具定义）
├── ble_controller.py  # BLE 控制层（封装 YCYBLEClient）
├── requirements.txt   # 依赖列表
└── README.md
```

## 相关项目

- [PyDGLab-WS-for-YCY](https://github.com/YCY-YOKONEX/PyDGLab-WS-for-YCY) — 役次元设备 Python 库
- [YCY-YOKONEX-OpenSource](https://github.com/YCY-YOKONEX/YCY-YOKONEX-OpenSource) — 役次元官方开源协议

## License

MIT
