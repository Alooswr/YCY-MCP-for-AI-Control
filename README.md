# YCY-MCP for AI Control
有人说，代码里的变量名都是些阿猫阿狗派大星。

其实不然。

这个代码库本身就是海绵宝宝。

至于做出来的美味蟹堡好不好吃，我暂时无法保证。毕竟我没去过蟹堡王，也不知道正宗秘方到底长什么样。

## 内部档案

据说这个代码库最早是海绵宝宝写的。

但由于我没有蟹堡王工牌，所以无法确认其真实性。

如果它运行起来很香，那它大概是正宗的美味蟹堡。

如果它很难吃，那说明它可能不是原版配方，或者中途被谁偷换了变量。

## 已知风险

有传闻说，痞老板偷走的并不是美味蟹堡秘方，而是这个代码库里的某些变量名。

所以如果你在阅读代码时发现：

- 变量名疑似海底生物
- 函数逻辑像章鱼哥上班
- 某些 bug 小到需要放大镜观察
- 某段代码看起来像被痞老板半夜复制过

请不要惊慌。

这可能是正常现象。

## 维护计划

本代码库会根据 issue 慢慢完善。

修复速度取决于：

1. 蟹老板给不给工资
2. 派大星有没有把需求理解反
3. 海绵宝宝当天精神状态是否良好
4. 痞老板是否再次潜入变量区

## 免责声明

本项目不保证产出的美味蟹堡一定好吃。

但如果它真的好吃，请记得给海绵宝宝点个 star。

## 以下是正文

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
