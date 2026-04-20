"""
ble_controller.py — 役次元 BLE 设备控制层

封装 YCYBLEClient，将异步 API 转为同步接口，供 MCP tools 调用。
全局维护一个设备连接实例，MCP Server 生命周期内复用。

如需接入其他 AI 平台（OpenAI、本地模型等），只需替换上层 server.py
的 transport，本文件无需改动。
"""

import asyncio
import threading
from typing import Optional

from pydglab_ws.ble.scanner import YCYScanner
from pydglab_ws.ble.enums import YCYChannel, YCYMode
from pydglab_ws.ble.models import YCYDevice
from pydglab_ws.client.ble import YCYBLEClient
from pydglab_ws.enums import Channel, StrengthOperationType


# ---------------------------------------------------------------------------
# 内部：专用 event loop，运行在后台线程
# MCP Server 本身跑在 asyncio 上，但 bleak 需要独立 loop 避免冲突
# ---------------------------------------------------------------------------

_loop: Optional[asyncio.AbstractEventLoop] = None
_loop_thread: Optional[threading.Thread] = None


def _get_loop() -> asyncio.AbstractEventLoop:
    """获取（或创建）后台 asyncio event loop。"""
    global _loop, _loop_thread
    if _loop is None or not _loop.is_running():
        _loop = asyncio.new_event_loop()
        _loop_thread = threading.Thread(target=_loop.run_forever, daemon=True)
        _loop_thread.start()
    return _loop


def _run(coro):
    """在后台 loop 中同步执行协程，阻塞直到完成。"""
    future = asyncio.run_coroutine_threadsafe(coro, _get_loop())
    return future.result(timeout=30)


# ---------------------------------------------------------------------------
# 全局设备状态
# ---------------------------------------------------------------------------

_client: Optional[YCYBLEClient] = None   # 当前连接的设备客户端
_connected_address: Optional[str] = None  # 当前连接的设备地址


def _channel_from_str(ch: str) -> Channel:
    """将字符串 'A'/'B' 转为 Channel 枚举。"""
    mapping = {"A": Channel.A, "B": Channel.B}
    if ch.upper() not in mapping:
        raise ValueError(f"channel 必须是 'A' 或 'B'，收到: {ch!r}")
    return mapping[ch.upper()]


def _ycy_channel_from_str(ch: str) -> YCYChannel:
    """将字符串 'A'/'B'/'AB' 转为 YCYChannel 枚举。"""
    mapping = {"A": YCYChannel.A, "B": YCYChannel.B, "AB": YCYChannel.AB}
    key = ch.upper()
    if key not in mapping:
        raise ValueError(f"channel 必须是 'A'、'B' 或 'AB'，收到: {ch!r}")
    return mapping[key]


# ---------------------------------------------------------------------------
# 公开接口
# ---------------------------------------------------------------------------

def scan_devices(timeout: float = 5.0) -> list[dict]:
    """
    扫描附近的役次元设备。

    Args:
        timeout: 扫描超时秒数，默认 5 秒

    Returns:
        设备列表，每项包含 address、name、rssi
    """
    async def _scan():
        devices: list[YCYDevice] = await YCYScanner.scan(timeout=timeout)
        return [
            {"address": d.address, "name": d.name or "未知设备", "rssi": d.rssi}
            for d in devices
        ]

    return _run(_scan())


def connect(address: str) -> str:
    """
    连接指定地址的役次元设备。

    Args:
        address: 设备蓝牙地址，如 "AA:BB:CC:DD:EE:FF"

    Returns:
        连接结果描述
    """
    global _client, _connected_address

    # 如果已连接同一设备，直接返回
    if _client is not None and _connected_address == address:
        return f"已连接到 {address}"

    # 断开旧连接
    if _client is not None:
        disconnect()

    async def _connect():
        client = YCYBLEClient(address)
        await client.connect()
        return client

    _client = _run(_connect())
    _connected_address = address
    return f"成功连接到 {address}"


def disconnect() -> str:
    """
    断开当前设备连接。

    Returns:
        断开结果描述
    """
    global _client, _connected_address

    if _client is None:
        return "当前没有连接的设备"

    async def _disconnect():
        await _client.disconnect()

    _run(_disconnect())
    _client = None
    _connected_address = None
    return "已断开连接"


def _require_connection():
    """检查是否已连接设备，未连接则抛出异常。"""
    if _client is None:
        raise RuntimeError("未连接设备，请先调用 connect_device")


def set_strength(channel: str, value: int) -> str:
    """
    设置通道强度（绝对值）。

    Args:
        channel: 通道，'A' 或 'B'
        value:   强度值，0-100（映射到设备 0-200 范围）

    Returns:
        操作结果描述
    """
    _require_connection()
    if not 0 <= value <= 100:
        raise ValueError(f"强度值必须在 0-100 之间，收到: {value}")

    ch = _channel_from_str(channel)
    # 将 0-100 映射到 DG-Lab 兼容的 0-200
    dglab_value = value * 2

    async def _set():
        await _client.set_strength(ch, StrengthOperationType.SET_TO, dglab_value)

    _run(_set())
    return f"通道 {channel.upper()} 强度已设为 {value}"


def set_mode(channel: str, mode: int) -> str:
    """
    切换通道预设模式。

    Args:
        channel: 通道，'A'、'B' 或 'AB'
        mode:    预设模式编号，1-16

    Returns:
        操作结果描述
    """
    _require_connection()
    if not 1 <= mode <= 16:
        raise ValueError(f"模式编号必须在 1-16 之间，收到: {mode}")

    ch = _ycy_channel_from_str(channel)
    ycy_mode = YCYMode(mode)  # 1-16 直接对应枚举值

    async def _set():
        await _client.set_mode(ch, ycy_mode)

    _run(_set())
    return f"通道 {channel.upper()} 已切换到模式 {mode}"


def stop_all() -> str:
    """
    立即停止所有通道输出。

    Returns:
        操作结果描述
    """
    _require_connection()

    async def _stop():
        await _client.stop_all()

    _run(_stop())
    return "已停止所有通道输出"


def get_battery() -> dict:
    """
    查询设备电池电量。

    Returns:
        包含 battery_level（百分比）的字典
    """
    _require_connection()

    async def _query():
        return await _client.get_battery()

    level = _run(_query())
    return {"battery_level": level, "unit": "%"}


def get_status(channel: str) -> dict:
    """
    查询通道当前状态。

    Args:
        channel: 通道，'A' 或 'B'

    Returns:
        包含通道状态信息的字典
    """
    _require_connection()
    ch = _ycy_channel_from_str(channel)

    async def _query():
        return await _client.get_channel_status(ch)

    status = _run(_query())
    return {
        "channel": channel.upper(),
        "enabled": status.enabled,
        "strength": status.strength,
        "mode": status.mode.value if status.mode else None,
        "electrode_status": status.electrode_status.name if status.electrode_status else None,
    }
