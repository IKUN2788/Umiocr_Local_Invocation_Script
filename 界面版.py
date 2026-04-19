# -*- coding: UTF-8 -*-
import sys
import os
import requests
import json
import base64
from PyQt5.QtWidgets import (QApplication, QWidget, QVBoxLayout, QHBoxLayout, 
                             QPushButton, QTextEdit, QListWidget, QFileDialog, 
                             QMessageBox, QLabel, QSplitter)
from PyQt5.QtCore import Qt, QThread, pyqtSignal

def image_to_base64(image_path):
    """
    将图片文件转换为Base64编码字符串。
    """
    with open(image_path, "rb") as image_file:
        img_data = image_file.read()
        base64_encoded = base64.b64encode(img_data)
        base64_str = base64_encoded.decode('utf-8').replace('\n', '')
    return base64_str


class OCRThread(QThread):
    progress = pyqtSignal(str)
    finished = pyqtSignal()
    error = pyqtSignal(str)

    def __init__(self, image_paths):
        super().__init__()
        self.image_paths = image_paths
        self.is_running = True

    def run(self):
        url = "http://127.0.0.1:1224/api/ocr"
        headers = {"Content-Type": "application/json"}
        
        for path in self.image_paths:
            if not self.is_running:
                break
                
            try:
                filename = os.path.basename(path)
                self.progress.emit(f"=== 正在识别: {filename} ===\n")
                base64_str = image_to_base64(path)
                data = {"base64": base64_str}
                
                # 设置超时时间为10秒，避免一直卡住
                response = requests.post(url, data=json.dumps(data), headers=headers, timeout=10)
                
                if response.status_code == 200:
                    res_dict = json.loads(response.text)
                    if res_dict.get('code') == 100:
                        text_result = "\n".join([i['text'] for i in res_dict['data']])
                        self.progress.emit(text_result + "\n\n")
                    else:
                        self.progress.emit(f"识别失败或没有文字: {res_dict}\n\n")
                else:
                    self.progress.emit(f"请求失败，状态码: {response.status_code}\n\n")
                    
            except requests.exceptions.ConnectionError:
                self.error.emit("无法连接到UmiOCR！\n请检查UmiOCR是否已开启，并且启用了HTTP服务(端口1224)。")
                break
            except Exception as e:
                self.progress.emit(f"发生错误: {str(e)}\n\n")
                
        self.finished.emit()
        
    def stop(self):
        self.is_running = False


class DragListWidget(QListWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAcceptDrops(True)
        self.setSelectionMode(QListWidget.ExtendedSelection)

    def dragEnterEvent(self, event):
        if event.mimeData().hasUrls():
            event.accept()
        else:
            event.ignore()

    def dragMoveEvent(self, event):
        if event.mimeData().hasUrls():
            event.accept()
        else:
            event.ignore()

    def dropEvent(self, event):
        if event.mimeData().hasUrls():
            event.setDropAction(Qt.CopyAction)
            event.accept()
            for url in event.mimeData().urls():
                if url.isLocalFile():
                    file_path = url.toLocalFile()
                    # 过滤常见的图片格式
                    if file_path.lower().endswith(('.png', '.jpg', '.jpeg', '.bmp', '.webp')):
                        # 防止重复添加
                        items = [self.item(i).text() for i in range(self.count())]
                        if file_path not in items:
                            self.addItem(file_path)
        else:
            event.ignore()


class UmiOCRApp(QWidget):
    def __init__(self):
        super().__init__()
        self.initUI()
        self.ocr_thread = None

    def initUI(self):
        self.setWindowTitle('UmiOCR 批量识别工具')
        self.resize(800, 600)

        main_layout = QVBoxLayout()

        # --- 顶部按钮区 ---
        btn_layout = QHBoxLayout()
        
        self.btn_select = QPushButton('选择图片')
        self.btn_select.clicked.connect(self.select_images)
        
        self.btn_clear_list = QPushButton('清空列表')
        self.btn_clear_list.clicked.connect(self.clear_images)
        
        self.btn_start = QPushButton('开始识别')
        self.btn_start.clicked.connect(self.start_ocr)
        
        self.btn_copy = QPushButton('复制结果')
        self.btn_copy.clicked.connect(self.copy_result)
        
        self.btn_clear_text = QPushButton('清空结果')
        self.btn_clear_text.clicked.connect(self.clear_text)

        btn_layout.addWidget(self.btn_select)
        btn_layout.addWidget(self.btn_clear_list)
        btn_layout.addWidget(self.btn_start)
        btn_layout.addWidget(self.btn_copy)
        btn_layout.addWidget(self.btn_clear_text)

        # --- 主体区域 (使用分割器可以自由调整左右比例) ---
        splitter = QSplitter(Qt.Horizontal)

        # 左侧：图片列表
        left_widget = QWidget()
        left_layout = QVBoxLayout(left_widget)
        left_layout.setContentsMargins(0, 0, 0, 0)
        self.label_list = QLabel('待识别图片 (支持拖拽入内):')
        self.list_widget = DragListWidget()
        left_layout.addWidget(self.label_list)
        left_layout.addWidget(self.list_widget)

        # 右侧：识别结果展示
        right_widget = QWidget()
        right_layout = QVBoxLayout(right_widget)
        right_layout.setContentsMargins(0, 0, 0, 0)
        self.label_result = QLabel('识别结果:')
        self.text_result = QTextEdit()
        self.text_result.setReadOnly(True)
        right_layout.addWidget(self.label_result)
        right_layout.addWidget(self.text_result)

        splitter.addWidget(left_widget)
        splitter.addWidget(right_widget)
        splitter.setSizes([300, 500])

        # 添加到主布局
        main_layout.addLayout(btn_layout)
        main_layout.addWidget(splitter)
        
        self.setLayout(main_layout)

    def select_images(self):
        files, _ = QFileDialog.getOpenFileNames(
            self, "选择图片", "", "Images (*.png *.jpg *.jpeg *.bmp *.webp);;All Files (*)"
        )
        if files:
            current_items = [self.list_widget.item(i).text() for i in range(self.list_widget.count())]
            for f in files:
                if f not in current_items:
                    self.list_widget.addItem(f)

    def clear_images(self):
        self.list_widget.clear()

    def clear_text(self):
        self.text_result.clear()

    def copy_result(self):
        text = self.text_result.toPlainText()
        if text:
            clipboard = QApplication.clipboard()
            clipboard.setText(text)
            QMessageBox.information(self, "提示", "识别结果已复制到剪贴板！")
        else:
            QMessageBox.warning(self, "提示", "没有可复制的内容！")

    def start_ocr(self):
        count = self.list_widget.count()
        if count == 0:
            QMessageBox.warning(self, "提示", "请先添加要识别的图片！")
            return

        image_paths = [self.list_widget.item(i).text() for i in range(count)]
        
        self.btn_start.setEnabled(False)
        self.btn_select.setEnabled(False)
        
        self.ocr_thread = OCRThread(image_paths)
        self.ocr_thread.progress.connect(self.update_result)
        self.ocr_thread.error.connect(self.show_error)
        self.ocr_thread.finished.connect(self.ocr_finished)
        self.ocr_thread.start()

    def update_result(self, text):
        self.text_result.append(text)
        # 自动滚动到最底部
        self.text_result.ensureCursorVisible()

    def show_error(self, error_msg):
        QMessageBox.critical(self, "UmiOCR 连接失败", error_msg)

    def ocr_finished(self):
        self.btn_start.setEnabled(True)
        self.btn_select.setEnabled(True)
        QMessageBox.information(self, "完成", "所有图片识别任务已结束！")

    def closeEvent(self, event):
        # 关闭窗口时停止线程
        if self.ocr_thread and self.ocr_thread.isRunning():
            self.ocr_thread.stop()
            self.ocr_thread.wait()
        event.accept()

if __name__ == '__main__':
    app = QApplication(sys.argv)
    
    # 设置高分辨率支持
    app.setAttribute(Qt.AA_EnableHighDpiScaling)
    
    window = UmiOCRApp()
    window.show()
    sys.exit(app.exec_())
