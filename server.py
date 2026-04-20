"""
server.py — 役次元设备 MCP Server

使用 FastMCP 将设备控制能力暴露为 MCP tools，供 Claude（或其他 AI）调用。

传输模式：stdio（Claude Desktop 直接启动本进程通信）

如需接入其他 AI 平台，只需修改底部 mcp.run() 的 transport 参数：
  - "stdio"            → Claude Desktop / Claude Code（当前默认）
  - "streamable-http"  → 任意支持 MCP HTTP 的客户端（OpenAI、本地模型等）
  - "sse"              → 旧版 SSE 客户端

工具列表：
  scan_devices      扫描附近役次元设备
  connect_device    连接指定设备
  disconnect_device 断开当前连接
  set_strength      设置通道强度
  set_mode          切换预设模式
  stop_all          立即停止所有输出
  get_battery       查询电池电量
  get_status        查询通道状态
"""

from mcp.server.fastmcp import FastMCP
import ble_controller as ble

# ---------------------------------------------------------------------------
# 初始化 MCP Server
# ---------------------------------------------------------------------------

mcp = FastMCP(
    "YCY Device Controller",
    # 服务描述，AI 会读取这段文字来理解服务能力
    instructions=(
        "你可以通过这些工具控制役次元 (YCY/YOKONEX) 电刺激设备。"
        "使用前请先扫描设备并连接，之后再进行强度、模式等控制操作。"
        "强度范围 0-100，模式编号 1-16。"
        "安全提示：操作前请确认用户已同意，stop_all 可随时停止所有输出。"
    ),
)


# ---------------------------------------------------------------------------
# 工具定义
# ---------------------------------------------------------------------------

# [AI接入预留] 以下每个 @mcp.tool() 即为一个暴露给 AI 的能力单元。
# 如需接入非 Claude 的 AI，可将这些函数包装为 REST API（FastAPI/Flask），
# 或直接替换底部 mcp.run() 的 transport 为 "streamable-http"。


@mcp.tool()
def scan_devices(timeout: float = 5.0) -> list[dict]:
    """
    扫描附近的役次元蓝牙设备。

    Args:
        timeout: 扫描超时秒数（默认 5 秒，建议 3-10 秒）

    Returns:
        设备列表，每项包含 address（蓝牙地址）、name（设备名）、rssi（信号强度）
    """
    return ble.scan_devices(timeout=timeout)


@mcp.tool()
def connect_device(address: str) -> str:
    """
    通过蓝牙地址连接役次元设备。连接后才能进行控制操作。

    Args:
        address: 设备蓝牙地址，格式如 "AA:BB:CC:DD:EE:FF"，从 scan_devices 结果中获取

    Returns:
        连接结果描述
    """
    return ble.connect(address)


@mcp.tool()
def disconnect_device() -> str:
    """
    断开当前连接的役次元设备。

    Returns:
        断开结果描述
    """
    return ble.disconnect()


@mcp.tool()
def set_strength(channel: str, value: int) -> str:
    """
    设置指定通道的电刺激强度。

    Args:
        channel: 通道名称，'A' 或 'B'
        value:   强度值，整数，范围 0-100（0 为关闭，100 为最大）

    Returns:
        操作结果描述
    """
    return ble.set_strength(channel, value)


@mcp.tool()
def set_mode(channel: str, mode: int) -> str:
    """
    切换指定通道的预设波形模式。

    Args:
        channel: 通道名称，'A'、'B' 或 'AB'（同时设置两个通道）
        mode:    预设模式编号，整数，范围 1-16

    Returns:
        操作结果描述
    """
    return ble.set_mode(channel, mode)


@mcp.tool()
def stop_all() -> str:
    """
    立即停止所有通道的电刺激输出。紧急情况下使用。

    Returns:
        操作结果描述
    """
    return ble.stop_all()


@mcp.tool()
def get_battery() -> dict:
    """
    查询设备当前电池电量。

    Returns:
        包含 battery_level（百分比数值）和 unit（单位 "%"）的字典
    """
    return ble.get_battery()


@mcp.tool()
def get_status(channel: str) -> dict:
    """
    查询指定通道的当前状态，包括强度、模式、电极连接情况。

    Args:
        channel: 通道名称，'A' 或 'B'

    Returns:
        包含 channel、enabled、strength、mode、electrode_status 的字典
    """
    return ble.get_status(channel)


# ---------------------------------------------------------------------------
# 启动入口
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    # [AI接入预留] 修改 transport 参数即可切换接入方式：
    #   "stdio"            → Claude Desktop（当前模式，无需额外配置）
    #   "streamable-http"  → HTTP 模式，默认监听 http://localhost:8000/mcp
    #   "sse"              → SSE 模式（旧版兼容）
    mcp.run(transport="stdio")
