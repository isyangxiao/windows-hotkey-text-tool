# 重复输入快捷键工具

基于 Windows 全局快捷键的轻量文本输入工具，用于解决实际工作中**重复输入固定文本**的问题。
请直接下载压缩包：运行start_hotkey_hidden.vbs文件就可以了，若有调整请直接修改hotkey_config.json文件。

## Features
- 多快捷键映射多段文本
- 修改 `hotkey_config.json` 后自动热更新
- 兼容旧版单条配置格式
- 保持现有 `bat` / `vbs` 便携启动方式不变
- 本地运行、轻量、易维护

## Use Cases
适合以下场景：
- 客服常用回复
- 文员/行政固定说明
- 测试反馈模板
- 常用地址、签名、编号前缀
- 其他高频重复输入内容

## Quick Start
### 1. 启动
推荐后台启动：

- `start_hotkey_hidden.vbs`

如需看到启动过程：

- `start_hotkey.bat`

### 2. 配置
编辑 `hotkey_config.json`：

```json
{
  "hotkeys": [
    {"hotkey": "CTRL+ALT+H", "text": "您好，资料已收到。"},
    {"hotkey": "CTRL+ALT+J", "text": "请稍候，我正在为您处理。"},
    {"hotkey": "CTRL+ALT+K", "text": "感谢您的配合。"}
  ]
}
```

### 3. 使用
在任意可输入文本的位置按下对应快捷键，程序会自动输入预设文本。

## Config
### 推荐格式
```json
{
  "hotkeys": [
    {"hotkey": "CTRL+ALT+H", "text": "hello"},
    {"hotkey": "CTRL+ALT+K", "text": "world"}
  ]
}
```

### 兼容旧格式
```json
{
  "hotkey": "CTRL+ALT+H",
  "text": "hello"
}
```

### 支持的修饰键
- `CTRL`
- `ALT`
- `SHIFT`
- `WIN`

### 支持的常见主键
- `A` - `Z`
- `0` - `9`
- `F1` - `F24`
- `UP` / `DOWN` / `LEFT` / `RIGHT`
- `SPACE` / `TAB` / `ENTER` / `ESC`

## Hot Reload
程序运行中直接修改并保存 `hotkey_config.json` 即可自动生效，无需重启。

支持：
- 修改文本
- 新增快捷键
- 删除快捷键
- 修改快捷键组合

如果新配置无效，程序会保留旧配置继续运行。

## Start / Stop
### Start
- `start_hotkey.bat`
- `start_hotkey_hidden.vbs`

### Stop
- `stop_hotkey.bat`
- `stop_hotkey.vbs`

程序退出时会自动注销全部已注册快捷键。

## FAQ
### 快捷键没反应
请检查：
- 程序是否已启动
- 当前焦点位置是否可输入文本
- 快捷键是否被其他程序占用
- 配置文件是否写错

### 修改配置后没生效
请检查：
- 文件是否已保存
- JSON 格式是否正确
- 快捷键名称是否受支持

### 快捷键注册失败
通常是该快捷键已被系统或其他程序占用，请更换组合键。

## Docs
- [操作文档](./操作文档.md)
- [项目说明解析文档](./项目说明解析文档.md)
