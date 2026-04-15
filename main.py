# -*- coding: utf-8 -*-
"""
数字图像处理系统主程序
集成图像处理算法和GUI界面的业务逻辑
"""

import sys
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QFileDialog, QMessageBox, QVBoxLayout
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QImage, QPixmap

# 导入自定义模块
from ui_window import MainWindow
from image_processor import ImageProcessor


class ImageProcessingApp(MainWindow):
    """
    图像处理应用程序主类
    继承自MainWindow，添加业务逻辑
    """

    def __init__(self):
        super().__init__()
        self.current_image = None  # 当前原图
        self.processed_image = None  # 处理后的图像
        self.background_image = None  # 背景图
        self.target_image = None  # 目标图
        self.figure = None  # matplotlib图形对象
        self.canvas = None  # matplotlib画布

        # 初始化matplotlib设置
        self.init_matplotlib()

        # 连接信号和槽
        self.connect_signals()

        # 初始化直方图显示
        self.init_histogram_display()

    def init_matplotlib(self):
        """初始化matplotlib设置，支持中文显示"""
        plt.rcParams['font.sans-serif'] = ['Microsoft YaHei', 'SimHei']  # 支持中文的字体
        plt.rcParams['axes.unicode_minus'] = False  # 解决负号显示问题

    def connect_signals(self):
        """连接所有信号和槽"""
        # 菜单栏信号
        self.open_action.triggered.connect(self.open_image)
        self.save_action.triggered.connect(self.save_image)
        self.exit_action.triggered.connect(self.close)

        # 直方图与对比度选项卡
        self.show_hist_btn.clicked.connect(self.show_histogram)
        self.equalize_btn.clicked.connect(self.histogram_equalization)
        self.match_btn.clicked.connect(self.histogram_matching)
        self.alpha_slider.valueChanged.connect(self.update_alpha_label)
        self.beta_slider.valueChanged.connect(self.update_beta_label)
        self.gamma_slider.valueChanged.connect(self.update_gamma_label)
        self.contrast_apply_btn.clicked.connect(self.apply_contrast)

        # 几何变换选项卡
        self.rotate_btn.clicked.connect(self.rotate_image)
        self.scale_slider.valueChanged.connect(self.update_scale_label)
        self.scale_btn.clicked.connect(self.scale_image)
        self.flip_h_btn.clicked.connect(self.flip_horizontal)
        self.flip_v_btn.clicked.connect(self.flip_vertical)

        # 噪声与滤波选项卡
        self.noise_slider.valueChanged.connect(self.update_noise_label)
        self.add_noise_btn.clicked.connect(self.add_noise)
        self.spatial_filter_btn.clicked.connect(self.apply_spatial_filter)
        self.cutoff_slider.valueChanged.connect(self.update_cutoff_label)
        self.freq_filter_btn.clicked.connect(self.apply_frequency_filter)

        # 边缘提取选项卡
        self.roberts_btn.clicked.connect(lambda: self.edge_detection('roberts'))
        self.prewitt_btn.clicked.connect(lambda: self.edge_detection('prewitt'))
        self.sobel_btn.clicked.connect(lambda: self.edge_detection('sobel'))
        self.laplacian_btn.clicked.connect(lambda: self.edge_detection('laplacian'))

        # 目标提取选项卡
        self.load_bg_btn.clicked.connect(self.load_background)
        self.load_target_btn.clicked.connect(self.load_target)
        self.extract_btn.clicked.connect(self.extract_target)

    def init_histogram_display(self):
        """初始化直方图显示区域"""
        # 创建matplotlib图形和画布
        self.figure, self.ax = plt.subplots(figsize=(8, 4))
        self.canvas = FigureCanvas(self.figure)

        # 将画布添加到直方图显示区域
        layout = QVBoxLayout(self.hist_widget)
        layout.addWidget(self.canvas)

        # 初始显示空白直方图
        self.ax.set_title("图像直方图")
        self.ax.set_xlabel("灰度值")
        self.ax.set_ylabel("频数")
        self.canvas.draw()

    def open_image(self):
        """打开图像文件"""
        try:
            file_path, _ = QFileDialog.getOpenFileName(
                self, "选择图像文件", "",
                "图像文件 (*.png *.jpg *.jpeg *.bmp *.tiff);;所有文件 (*.*)"
            )

            if file_path:
                # 使用安全的图像读取方法
                self.current_image = ImageProcessor.safe_imread(file_path)

                if self.current_image is not None:
                    # 显示原图
                    self.display_image(self.current_image, self.original_label)
                    # 清空处理结果
                    self.processed_image = None
                    self.result_label.setPixmap(QPixmap())
                    self.result_label.setText("处理结果将显示在这里")
                    # 显示原图直方图
                    self.show_histogram()
                else:
                    QMessageBox.critical(self, "错误", "图像读取失败！")

        except Exception as e:
            QMessageBox.critical(self, "错误", f"打开图像失败：{str(e)}")

    def save_image(self):
        """保存处理后的图像"""
        if self.processed_image is None:
            QMessageBox.warning(self, "警告", "没有可保存的处理结果！")
            return

        try:
            file_path, _ = QFileDialog.getSaveFileName(
                self, "保存图像", "",
                "PNG文件 (*.png);;JPEG文件 (*.jpg);;BMP文件 (*.bmp)"
            )

            if file_path:
                success = ImageProcessor.safe_imwrite(file_path, self.processed_image)
                if success:
                    QMessageBox.information(self, "成功", "图像保存成功！")
                else:
                    QMessageBox.critical(self, "错误", "图像保存失败！")

        except Exception as e:
            QMessageBox.critical(self, "错误", f"保存图像失败：{str(e)}")

    def check_image_loaded(self):
        """检查是否已加载图像"""
        if self.current_image is None:
            QMessageBox.warning(self, "警告", "请先打开一张图像！")
            return False
        return True

    def update_processed_image(self, processed_image):
        """更新处理后的图像显示"""
        self.processed_image = processed_image
        self.display_image(processed_image, self.result_label)
        # 更新直方图显示
        self.show_histogram()

    def show_histogram(self):
        """显示当前图像的直方图"""
        if not self.check_image_loaded():
            return

        try:
            # 清空当前图形
            self.ax.clear()

            # 计算原图直方图
            if self.current_image is not None:
                original_hist = ImageProcessor.calculate_histogram(self.current_image)
                self.ax.plot(original_hist, color='blue', alpha=0.7, label='原图')

            # 计算处理后图像直方图
            if self.processed_image is not None:
                processed_hist = ImageProcessor.calculate_histogram(self.processed_image)
                self.ax.plot(processed_hist, color='red', alpha=0.7, label='处理后')

            self.ax.set_title("图像直方图")
            self.ax.set_xlabel("灰度值")
            self.ax.set_ylabel("频数")
            self.ax.legend()
            self.ax.grid(True, alpha=0.3)

            self.canvas.draw()

        except Exception as e:
            QMessageBox.critical(self, "错误", f"显示直方图失败：{str(e)}")

    def histogram_equalization(self):
        """直方图均衡化"""
        if not self.check_image_loaded():
            return

        try:
            result = ImageProcessor.histogram_equalization(self.current_image)
            self.update_processed_image(result)
        except Exception as e:
            QMessageBox.critical(self, "错误", f"直方图均衡化失败：{str(e)}")

    def histogram_matching(self):
        """直方图匹配"""
        if not self.check_image_loaded():
            return

        try:
            # 选择参考图像
            file_path, _ = QFileDialog.getOpenFileName(
                self, "选择参考图像", "",
                "图像文件 (*.png *.jpg *.jpeg *.bmp *.tiff)"
            )

            if file_path:
                reference_image = ImageProcessor.safe_imread(file_path)
                if reference_image is not None:
                    result = ImageProcessor.histogram_matching(self.current_image, reference_image)
                    self.update_processed_image(result)
                else:
                    QMessageBox.critical(self, "错误", "参考图像读取失败！")

        except Exception as e:
            QMessageBox.critical(self, "错误", f"直方图匹配失败：{str(e)}")

    def update_alpha_label(self, value):
        """更新Alpha值标签"""
        alpha = value / 100.0
        self.alpha_value.setText(f"{alpha:.2f}")

    def update_beta_label(self, value):
        """更新Beta值标签"""
        self.beta_value.setText(str(value))

    def update_gamma_label(self, value):
        """更新Gamma值标签"""
        gamma = value / 10.0
        self.gamma_value.setText(f"{gamma:.1f}")

    def apply_contrast(self):
        """应用对比度调整"""
        if not self.check_image_loaded():
            return

        try:
            alpha = self.alpha_slider.value() / 100.0
            beta = self.beta_slider.value()
            gamma = self.gamma_slider.value() / 10.0

            # 根据滑块状态决定使用线性变换还是Gamma校正
            if self.gamma_slider.value() != 10:  # Gamma值不是默认值
                result = ImageProcessor.contrast_enhancement(
                    self.current_image, 'gamma', gamma=gamma
                )
            else:
                result = ImageProcessor.contrast_enhancement(
                    self.current_image, 'linear', alpha=alpha, beta=beta
                )

            self.update_processed_image(result)
        except Exception as e:
            QMessageBox.critical(self, "错误", f"对比度调整失败：{str(e)}")

    def rotate_image(self):
        """旋转图像"""
        if not self.check_image_loaded():
            return

        try:
            angle_text = self.angle_input.text()
            try:
                angle = float(angle_text)
            except ValueError:
                QMessageBox.warning(self, "警告", "请输入有效的旋转角度！")
                return

            result = ImageProcessor.geometric_transform(
                self.current_image, 'rotate', angle=angle
            )
            self.update_processed_image(result)
        except Exception as e:
            QMessageBox.critical(self, "错误", f"图像旋转失败：{str(e)}")

    def update_scale_label(self, value):
        """更新缩放比例标签"""
        scale = value / 100.0
        self.scale_value.setText(f"{scale:.2f}")

    def scale_image(self):
        """缩放图像"""
        if not self.check_image_loaded():
            return

        try:
            scale = self.scale_slider.value() / 100.0
            result = ImageProcessor.geometric_transform(
                self.current_image, 'scale', scale=scale
            )
            self.update_processed_image(result)
        except Exception as e:
            QMessageBox.critical(self, "错误", f"图像缩放失败：{str(e)}")

    def flip_horizontal(self):
        """水平镜像"""
        if not self.check_image_loaded():
            return

        try:
            result = ImageProcessor.geometric_transform(
                self.current_image, 'flip_h'
            )
            self.update_processed_image(result)
        except Exception as e:
            QMessageBox.critical(self, "错误", f"水平镜像失败：{str(e)}")

    def flip_vertical(self):
        """垂直镜像"""
        if not self.check_image_loaded():
            return

        try:
            result = ImageProcessor.geometric_transform(
                self.current_image, 'flip_v'
            )
            self.update_processed_image(result)
        except Exception as e:
            QMessageBox.critical(self, "错误", f"垂直镜像失败：{str(e)}")

    def update_noise_label(self, value):
        """更新噪声强度标签"""
        strength = value / 1000.0  # 转换为合适的范围
        self.noise_value.setText(f"{strength:.3f}")

    def add_noise(self):
        """添加噪声"""
        if not self.check_image_loaded():
            return

        try:
            noise_type_index = self.noise_combo.currentIndex()
            noise_type = 'gaussian' if noise_type_index == 0 else 'salt_pepper'

            noise_strength = self.noise_slider.value() / 1000.0

            if noise_type == 'gaussian':
                result = ImageProcessor.add_noise(
                    self.current_image, noise_type,
                    mean=0, var=noise_strength**2
                )
            else:
                result = ImageProcessor.add_noise(
                    self.current_image, noise_type,
                    salt_ratio=noise_strength
                )

            self.update_processed_image(result)
        except Exception as e:
            QMessageBox.critical(self, "错误", f"添加噪声失败：{str(e)}")

    def apply_spatial_filter(self):
        """应用空域滤波"""
        if not self.check_image_loaded():
            return

        try:
            # 确定选择的滤波器类型
            if self.mean_filter_radio.isChecked():
                filter_type = 'mean'
            elif self.median_filter_radio.isChecked():
                filter_type = 'median'
            else:
                filter_type = 'gaussian'

            # 获取核大小
            kernel_index = self.kernel_combo.currentIndex()
            kernel_size = [3, 5, 7, 9][kernel_index]

            result = ImageProcessor.spatial_filtering(
                self.current_image, filter_type, kernel_size
            )
            self.update_processed_image(result)
        except Exception as e:
            QMessageBox.critical(self, "错误", f"空域滤波失败：{str(e)}")

    def update_cutoff_label(self, value):
        """更新截止频率标签"""
        cutoff = value / 100.0
        self.cutoff_value.setText(f"{cutoff:.2f}")

    def apply_frequency_filter(self):
        """应用频域滤波"""
        if not self.check_image_loaded():
            return

        try:
            # 确定选择的滤波器类型
            if self.ideal_lp_radio.isChecked():
                filter_type = 'ideal_lp'
            elif self.ideal_hp_radio.isChecked():
                filter_type = 'ideal_hp'
            elif self.butter_lp_radio.isChecked():
                filter_type = 'butterworth_lp'
            else:
                filter_type = 'butterworth_hp'

            cutoff_freq = self.cutoff_slider.value() / 100.0

            result = ImageProcessor.frequency_filtering(
                self.current_image, filter_type, cutoff_freq
            )
            self.update_processed_image(result)
        except Exception as e:
            QMessageBox.critical(self, "错误", f"频域滤波失败：{str(e)}")

    def edge_detection(self, operator):
        """边缘检测"""
        if not self.check_image_loaded():
            return

        try:
            result = ImageProcessor.edge_detection(self.current_image, operator)
            self.update_processed_image(result)
        except Exception as e:
            QMessageBox.critical(self, "错误", f"边缘检测失败：{str(e)}")

    def load_background(self):
        """加载背景图"""
        try:
            file_path, _ = QFileDialog.getOpenFileName(
                self, "选择背景图像", "",
                "图像文件 (*.png *.jpg *.jpeg *.bmp *.tiff);;所有文件 (*.*)"
            )

            if file_path:
                self.background_image = ImageProcessor.safe_imread(file_path)
                if self.background_image is not None:
                    self.bg_status_label.setText("背景图: 已加载")
                    self.bg_status_label.setStyleSheet("color: green;")
                else:
                    QMessageBox.critical(self, "错误", "背景图读取失败！")
                    self.bg_status_label.setText("背景图: 加载失败")
                    self.bg_status_label.setStyleSheet("color: red;")

        except Exception as e:
            QMessageBox.critical(self, "错误", f"加载背景图失败：{str(e)}")
            self.bg_status_label.setText("背景图: 加载失败")
            self.bg_status_label.setStyleSheet("color: red;")

    def load_target(self):
        """加载目标图"""
        try:
            file_path, _ = QFileDialog.getOpenFileName(
                self, "选择目标图像", "",
                "图像文件 (*.png *.jpg *.jpeg *.bmp *.tiff);;所有文件 (*.*)"
            )

            if file_path:
                self.target_image = ImageProcessor.safe_imread(file_path)
                if self.target_image is not None:
                    self.target_status_label.setText("目标图: 已加载")
                    self.target_status_label.setStyleSheet("color: green;")
                else:
                    QMessageBox.critical(self, "错误", "目标图读取失败！")
                    self.target_status_label.setText("目标图: 加载失败")
                    self.target_status_label.setStyleSheet("color: red;")

        except Exception as e:
            QMessageBox.critical(self, "错误", f"加载目标图失败：{str(e)}")
            self.target_status_label.setText("目标图: 加载失败")
            self.target_status_label.setStyleSheet("color: red;")

    def extract_target(self):
        """执行目标提取"""
        if self.background_image is None:
            QMessageBox.warning(self, "警告", "请先加载背景图！")
            return

        if self.target_image is None:
            QMessageBox.warning(self, "警告", "请先加载目标图！")
            return

        # 检查图像尺寸是否一致
        if self.background_image.shape != self.target_image.shape:
            QMessageBox.warning(self, "警告", "背景图和目标图的尺寸不一致！")
            return

        try:
            mask, extracted_target = ImageProcessor.target_extraction(
                self.background_image, self.target_image
            )

            # 更新处理结果
            self.processed_image = extracted_target
            self.display_image(extracted_target, self.result_label)

            # 更新原图显示为当前处理的目标图
            self.current_image = self.target_image.copy()
            self.display_image(self.target_image, self.original_label)

            # 更新直方图显示
            self.show_histogram()

            QMessageBox.information(self, "成功", "目标提取完成！")

        except Exception as e:
            QMessageBox.critical(self, "错误", f"目标提取失败：{str(e)}")

    def display_image(self, image, label):
        """
        在指定的 QLabel 中显示图像

        Args:
            image: 要显示的图像 (numpy.ndarray)
            label: 目标 QLabel
        """
        if image is None:
            return

        try:
            # 转换图像格式
            if len(image.shape) == 2:  # 灰度图
                height, width = image.shape
                qimage = QImage(image.data, width, height, width, QImage.Format_Grayscale8)
            else:  # 彩色图
                height, width, channels = image.shape
                bytes_per_line = channels * width
                qimage = QImage(image.data, width, height, bytes_per_line, QImage.Format_BGR888)

            # 缩放图像以适应标签大小
            pixmap = QPixmap.fromImage(qimage)
            scaled_pixmap = pixmap.scaled(
                label.size(),
                Qt.KeepAspectRatio,
                Qt.SmoothTransformation
            )
            label.setPixmap(scaled_pixmap)

        except Exception as e:
            QMessageBox.critical(self, "错误", f"显示图像失败：{str(e)}")


if __name__ == "__main__":
    # 创建应用程序
    app = QApplication(sys.argv)

    # 设置应用程序样式
    app.setStyle("Fusion")

    # 创建主窗口
    window = ImageProcessingApp()
    window.show()

    # 运行应用程序
    sys.exit(app.exec_())