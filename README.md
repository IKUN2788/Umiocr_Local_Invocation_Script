# UmiOCR 批量识别工具 (UmiOCR Batch Recognition Tool)

这是一款基于 PyQt5 和 [Umi-OCR](https://github.com/hiroi-sora/Umi-OCR) HTTP API 接口开发的轻量级图片文字批量识别可视化工具。你可以轻松地拖拽单张或多张图片到软件中，实现一键批量文字提取，并快速复制结果。

## ✨ 主要特性

- **图形化界面 (GUI)**：采用 PyQt5 构建，左右分栏设计，支持自定义调整图片列表和识别结果区域的大小比例。
- **拖拽与多选支持**：支持点击按钮多选图片，或者直接将图片文件拖拽至左侧列表区域。
- **后台异步处理**：引入 `QThread` 多线程机制，即使在批量识别大量图片时，主界面也不会卡顿或未响应。
- **智能错误提示**：若未开启 UmiOCR 或者端口配置错误，软件会自动捕获连接异常并弹出友好的提示窗口。
- **一键快捷操作**：提供“清空列表”、“清空结果”和“一键复制结果”等便捷功能。
- **单文件免安装**：提供已打包好的 `UmiOCR_Tool.exe`，双击即可运行，无需配置 Python 环境。

## ⚙️ 环境依赖与配置

在使用本工具前，请确保你已经安装并启动了 **Umi-OCR** 软件，并按照以下步骤配置 HTTP 服务：

1. 打开 Umi-OCR 软件，进入 **全局设置**。
2. 找到 **高级设置 -> HTTP 服务**。
3. 勾选 **允许 HTTP 服务**，并确保端口号设置为 `1224` (默认)。
4. 确保引擎已成功加载。

## 🚀 运行与使用

### 方式一：直接运行可执行文件（推荐）
如果你只是想使用本工具，直接在 `dist` 目录下找到 `UmiOCR_Tool.exe`，双击运行即可。

### 方式二：从源码运行
如果你想进行二次开发或在本地运行源码，请确保安装了 Python 3.x，并安装依赖包：

```bash
pip install PyQt5 requests
```

然后运行主程序：

```bash
python main.py
```

## 🛠️ 打包指南 (PyInstaller)

如果你修改了源码并希望重新打包为独立的可执行文件，可以使用以下命令：

1. 安装打包工具和图像处理库：
```bash
pip install pyinstaller pillow
```

2. 准备图标（将 `.png` 转为 `.ico`，如果已有 `.ico` 可跳过）：
```python
python -c "from PIL import Image; img = Image.open('ocr.png'); img.save('ocr.ico')"
```

3. 执行单文件无控制台打包：
```bash
pyinstaller -F -w -i ocr.ico --clean main.py
```

4. 打包完成后，在 `dist` 目录中找到你的 `.exe` 文件。

## 📄 许可证

本项目遵循 MIT 许可证。感谢 Umi-OCR 提供强大且易用的本地 OCR 引擎支持。
