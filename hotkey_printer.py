import json
import signal
import sys
import time
from pathlib import Path
import ctypes
from ctypes import wintypes


if hasattr(wintypes, "ULONG_PTR"):
    ULONG_PTR = wintypes.ULONG_PTR
else:
    ULONG_PTR = ctypes.c_uint64 if ctypes.sizeof(ctypes.c_void_p) == 8 else ctypes.c_uint32


CONFIG_PATH = Path(__file__).with_name("hotkey_config.json")
WM_HOTKEY = 0x0312
PM_REMOVE = 0x0001
CONFIG_POLL_INTERVAL = 0.5
HOTKEY_ID_START = 1
ACTIVE_HOTKEY_TEXTS: dict[int, str] = {}

MODIFIERS = {
    "ALT": 0x0001,
    "CTRL": 0x0002,
    "SHIFT": 0x0004,
    "WIN": 0x0008,
}

VK_KEYS = {
    **{chr(i): i for i in range(0x41, 0x5B)},
    **{str(i): 0x30 + i for i in range(10)},
    **{f"F{i}": 0x6F + i for i in range(1, 25)},
    "SPACE": 0x20,
    "TAB": 0x09,
    "ENTER": 0x0D,
    "ESC": 0x1B,
    "UP": 0x26,
    "DOWN": 0x28,
    "LEFT": 0x25,
    "RIGHT": 0x27,
}

KEYEVENTF_KEYUP = 0x0002
KEYEVENTF_UNICODE = 0x0004
INPUT_KEYBOARD = 1


class MOUSEINPUT(ctypes.Structure):
    _fields_ = [
        ("dx", wintypes.LONG),
        ("dy", wintypes.LONG),
        ("mouseData", wintypes.DWORD),
        ("dwFlags", wintypes.DWORD),
        ("time", wintypes.DWORD),
        ("dwExtraInfo", ULONG_PTR),
    ]


class KEYBDINPUT(ctypes.Structure):
    _fields_ = [
        ("wVk", wintypes.WORD),
        ("wScan", wintypes.WORD),
        ("dwFlags", wintypes.DWORD),
        ("time", wintypes.DWORD),
        ("dwExtraInfo", ULONG_PTR),
    ]


class HARDWAREINPUT(ctypes.Structure):
    _fields_ = [
        ("uMsg", wintypes.DWORD),
        ("wParamL", wintypes.WORD),
        ("wParamH", wintypes.WORD),
    ]


class INPUT_UNION(ctypes.Union):
    _fields_ = [
        ("mi", MOUSEINPUT),
        ("ki", KEYBDINPUT),
        ("hi", HARDWAREINPUT),
    ]


class INPUT(ctypes.Structure):
    _anonymous_ = ("u",)
    _fields_ = [
        ("type", wintypes.DWORD),
        ("u", INPUT_UNION),
    ]


user32 = ctypes.WinDLL("user32", use_last_error=True)

RegisterHotKey = user32.RegisterHotKey
RegisterHotKey.argtypes = [wintypes.HWND, ctypes.c_int, wintypes.UINT, wintypes.UINT]
RegisterHotKey.restype = wintypes.BOOL

UnregisterHotKey = user32.UnregisterHotKey
UnregisterHotKey.argtypes = [wintypes.HWND, ctypes.c_int]
UnregisterHotKey.restype = wintypes.BOOL

PeekMessageW = user32.PeekMessageW
PeekMessageW.argtypes = [ctypes.POINTER(wintypes.MSG), wintypes.HWND, wintypes.UINT, wintypes.UINT, wintypes.UINT]
PeekMessageW.restype = wintypes.BOOL

SendInput = user32.SendInput
SendInput.argtypes = [wintypes.UINT, ctypes.POINTER(INPUT), ctypes.c_int]
SendInput.restype = wintypes.UINT


def build_rule(hotkey: str, text: str, index: int) -> dict[str, object]:
    normalized_hotkey = str(hotkey).strip().upper()
    if not normalized_hotkey:
        raise ValueError(f"第 {index} 条规则的 hotkey 不能为空")

    mods, vk = parse_hotkey(normalized_hotkey)
    return {
        "hotkey": normalized_hotkey,
        "text": str(text),
        "mods": mods,
        "vk": vk,
    }


def normalize_rules(data: object) -> list[dict[str, object]]:
    if not isinstance(data, dict):
        raise ValueError("配置文件内容必须是 JSON 对象")

    if "hotkeys" in data:
        raw_rules = data["hotkeys"]
    elif "hotkey" in data or "text" in data:
        raw_rules = [{"hotkey": data.get("hotkey", ""), "text": data.get("text", "")}]
    else:
        raise ValueError("配置文件缺少 hotkeys 或旧格式 hotkey/text")

    if not isinstance(raw_rules, list) or not raw_rules:
        raise ValueError("配置项 hotkeys 必须是非空数组")

    rules: list[dict[str, object]] = []
    seen_hotkeys: set[str] = set()

    for index, item in enumerate(raw_rules, start=1):
        if not isinstance(item, dict):
            raise ValueError(f"第 {index} 条规则必须是对象")

        rule = build_rule(item.get("hotkey", ""), item.get("text", ""), index)
        hotkey = str(rule["hotkey"])

        if hotkey in seen_hotkeys:
            raise ValueError(f"检测到重复的快捷键: {hotkey}")
        seen_hotkeys.add(hotkey)
        rules.append(rule)

    return rules


def load_config() -> list[dict[str, object]]:
    with CONFIG_PATH.open("r", encoding="utf-8") as f:
        data = json.load(f)

    return normalize_rules(data)


def parse_hotkey(hotkey: str) -> tuple[int, int]:
    parts = [p.strip().upper() for p in hotkey.split("+") if p.strip()]
    if len(parts) < 2:
        raise ValueError("快捷键格式错误，示例: CTRL+ALT+H")

    mods = 0
    key = parts[-1]

    for mod in parts[:-1]:
        if mod not in MODIFIERS:
            raise ValueError(f"不支持的修饰键: {mod}")
        mods |= MODIFIERS[mod]

    vk = VK_KEYS.get(key)
    if vk is None:
        raise ValueError(f"不支持的按键: {key}")

    return mods, vk


def send_unicode_text(text: str):
    for ch in text:
        code = ord(ch)
        inputs = (INPUT * 2)()

        inputs[0].type = INPUT_KEYBOARD
        inputs[0].ki = KEYBDINPUT(0, code, KEYEVENTF_UNICODE, 0, 0)

        inputs[1].type = INPUT_KEYBOARD
        inputs[1].ki = KEYBDINPUT(0, code, KEYEVENTF_UNICODE | KEYEVENTF_KEYUP, 0, 0)

        sent = SendInput(2, inputs, ctypes.sizeof(INPUT))
        if sent != 2:
            err = ctypes.get_last_error()
            raise OSError(err, "SendInput 发送失败")


def register_hotkeys(rules: list[dict[str, object]]) -> dict[int, str]:
    hotkey_texts: dict[int, str] = {}
    registered_ids: list[int] = []

    try:
        for offset, rule in enumerate(rules):
            hotkey_id = HOTKEY_ID_START + offset
            ok = RegisterHotKey(None, hotkey_id, int(rule["mods"]), int(rule["vk"]))
            if not ok:
                err = ctypes.get_last_error()
                raise OSError(err, f"注册热键失败: {rule['hotkey']}（可能已被其他程序占用）")

            registered_ids.append(hotkey_id)
            hotkey_texts[hotkey_id] = str(rule["text"])
    except Exception:
        unregister_hotkeys(registered_ids)
        raise

    return hotkey_texts


def unregister_hotkeys(hotkey_ids: list[int]):
    for hotkey_id in hotkey_ids:
        UnregisterHotKey(None, hotkey_id)


def update_active_hotkey_texts(hotkey_texts: dict[int, str]):
    ACTIVE_HOTKEY_TEXTS.clear()
    ACTIVE_HOTKEY_TEXTS.update(hotkey_texts)


def replace_hotkeys(
    current_rules: list[dict[str, object]],
    current_hotkey_texts: dict[int, str],
    new_rules: list[dict[str, object]],
) -> tuple[list[dict[str, object]], dict[int, str], Exception | None]:
    unregister_hotkeys(list(current_hotkey_texts))

    try:
        new_hotkey_texts = register_hotkeys(new_rules)
        return new_rules, new_hotkey_texts, None
    except Exception as exc:
        try:
            restored_hotkey_texts = register_hotkeys(current_rules)
        except Exception as restore_exc:
            raise RuntimeError(f"新配置注册失败，且旧配置恢复失败: {restore_exc}") from exc
        return current_rules, restored_hotkey_texts, exc


def get_config_mtime() -> int | None:
    try:
        return CONFIG_PATH.stat().st_mtime_ns
    except FileNotFoundError:
        return None


def unregister_and_exit(*_args):
    unregister_hotkeys(list(ACTIVE_HOTKEY_TEXTS))
    ACTIVE_HOTKEY_TEXTS.clear()
    sys.exit(0)


def main():
    active_rules = load_config()
    active_hotkey_texts = register_hotkeys(active_rules)
    update_active_hotkey_texts(active_hotkey_texts)

    signal.signal(signal.SIGINT, unregister_and_exit)
    signal.signal(signal.SIGTERM, unregister_and_exit)

    observed_mtime = get_config_mtime()
    msg = wintypes.MSG()

    while True:
        while PeekMessageW(ctypes.byref(msg), None, 0, 0, PM_REMOVE):
            if msg.message == WM_HOTKEY:
                text = active_hotkey_texts.get(int(msg.wParam))
                if text is not None:
                    time.sleep(0.05)
                    send_unicode_text(text)

        latest_mtime = get_config_mtime()
        if latest_mtime is not None and latest_mtime != observed_mtime:
            observed_mtime = latest_mtime
            try:
                new_rules = load_config()
                active_rules, active_hotkey_texts, reload_error = replace_hotkeys(
                    active_rules,
                    active_hotkey_texts,
                    new_rules,
                )
                update_active_hotkey_texts(active_hotkey_texts)
                if reload_error is not None:
                    print(f"配置热更新失败，已保留旧配置: {reload_error}", file=sys.stderr)
            except Exception as exc:
                print(f"配置文件无效，已保留旧配置: {exc}", file=sys.stderr)

        time.sleep(CONFIG_POLL_INTERVAL)


if __name__ == "__main__":
    main()
