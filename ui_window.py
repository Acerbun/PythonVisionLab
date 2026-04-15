# -*- coding: utf-8 -*-
"""
图像处理软件主界面
使用 PyQt5 构建的 GUI 界面，负责布局和控件定义
不包含图像处理业务逻辑
"""

import sys
from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QTabWidget,
    QPushButton, QLabel, QSlider, QLineEdit, QComboBox, QRadioButton,
    QGroupBox, QFileDialog, QMenuBar, QAction, QApplication
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QImage, QPixmap


class MainWindow(QMainWindow):
    """
    主窗口类，负责整个 GUI 界面的布局
    """

    def __init__(self):
        super().__init__()
        self.setWindowTitle("数字图像处理系统")
        self.setGeometry(100, 100, 1200, 800)

        # 初始化UI
        self.init_ui()

    def init_ui(self):
        """初始化用户界面"""
        # 创建中央窗口部件
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        # 创建主布局
        main_layout = QVBoxLayout(central_widget)

        # 创建菜单栏
        self.create_menu_bar()

        # 创建主工作区（左右布局）
        work_area = QHBoxLayout()
        main_layout.addLayout(work_area)

        # 左侧控制面板
        left_panel = self.create_left_panel()
        work_area.addWidget(left_panel, stretch=1)

        # 右侧图像显示区
        right_panel = self.create_right_panel()
        work_area.addWidget(right_panel, stretch=2)

    def create_menu_bar(self):
        """创建菜单栏"""
        menu_bar = self.menuBar()

        # 文件菜单
        file_menu = menu_bar.addMenu("文件(&F)")

        # 打开原图
        open_action = QAction("打开原图(&O)", self)
        open_action.setShortcut("Ctrl+O")
        file_menu.addAction(open_action)
        self.open_action = open_action

        # 保存结果
        save_action = QAction("保存结果(&S)", self)
        save_action.setShortcut("Ctrl+S")
        file_menu.addAction(save_action)
        self.save_action = save_action

        # 分隔线
        file_menu.addSeparator()

        # 退出
        exit_action = QAction("退出(&X)", self)
        exit_action.setShortcut("Ctrl+Q")
        file_menu.addAction(exit_action)
        self.exit_action = exit_action

    def create_left_panel(self):
        """创建左侧控制面板"""
        panel = QWidget()
        layout = QVBoxLayout(panel)

        # 创建选项卡控件
        tab_widget = QTabWidget()
        layout.addWidget(tab_widget)

        # 创建各个选项卡
        self.create_histogram_tab(tab_widget)
        self.create_geometry_tab(tab_widget)
        self.create_filter_tab(tab_widget)
        self.create_edge_tab(tab_widget)
        self.create_target_extraction_tab(tab_widget)

        return panel

    def create_histogram_tab(self, tab_widget):
        """创建直方图与对比度选项卡"""
        tab = QWidget()
        layout = QVBoxLayout(tab)

        # 直方图操作组
        hist_group = QGroupBox("直方图操作")
        hist_layout = QVBoxLayout(hist_group)

        self.show_hist_btn = QPushButton("显示直方图")
        self.equalize_btn = QPushButton("直方图均衡化")
        self.match_btn = QPushButton("直方图匹配")

        hist_layout.addWidget(self.show_hist_btn)
        hist_layout.addWidget(self.equalize_btn)
        hist_layout.addWidget(self.match_btn)

        # 对比度调节组
        contrast_group = QGroupBox("对比度调节")
        contrast_layout = QVBoxLayout(contrast_group)

        # Alpha 增益
        alpha_layout = QHBoxLayout()
        alpha_layout.addWidget(QLabel("增益(α):") )
        self.alpha_slider = QSlider(Qt.Horizontal)
        self.alpha_slider.setRange(0, 300)  # 0.0 - 3.0
        self.alpha_slider.setValue(100)  # 默认 1.0
        self.alpha_value = QLabel("1.0")
        alpha_layout.addWidget(self.alpha_slider)
        alpha_layout.addWidget(self.alpha_value)

        # Beta 偏置
        beta_layout = QHBoxLayout()
        beta_layout.addWidget(QLabel("偏置(β):") )
        self.beta_slider = QSlider(Qt.Horizontal)
        self.beta_slider.setRange(-100, 100)  # -100 - 100
        self.beta_slider.setValue(0)  # 默认 0
        self.beta_value = QLabel("0")
        beta_layout.addWidget(self.beta_slider)
        beta_layout.addWidget(self.beta_value)

        # Gamma 校正
        gamma_layout = QHBoxLayout()
        gamma_layout.addWidget(QLabel("Gamma值:") )
        self.gamma_slider = QSlider(Qt.Horizontal)
        self.gamma_slider.setRange(10, 50)  # 0.1 - 5.0
        self.gamma_slider.setValue(10)  # 默认 1.0
        self.gamma_value = QLabel("1.0")
        gamma_layout.addWidget(self.gamma_slider)
        gamma_layout.addWidget(self.gamma_value)

        # 对比度应用按钮
        self.contrast_apply_btn = QPushButton("应用对比度调整")

        contrast_layout.addLayout(alpha_layout)
        contrast_layout.addLayout(beta_layout)
        contrast_layout.addLayout(gamma_layout)
        contrast_layout.addWidget(self.contrast_apply_btn)

        layout.addWidget(hist_group)
        layout.addWidget(contrast_group)
        layout.addStretch()

        tab_widget.addTab(tab, "直方图与对比度")

    def create_geometry_tab(self, tab_widget):
        """创建几何变换选项卡"""
        tab = QWidget()
        layout = QVBoxLayout(tab)

        # 旋转控制
        rotate_group = QGroupBox("旋转变换")
        rotate_layout = QVBoxLayout(rotate_group)

        angle_layout = QHBoxLayout()
        angle_layout.addWidget(QLabel("旋转角度:") )
        self.angle_input = QLineEdit("0")
        self.angle_input.setMaximumWidth(80)
        angle_layout.addWidget(self.angle_input)
        angle_layout.addWidget(QLabel("度") )

        self.rotate_btn = QPushButton("执行旋转")

        rotate_layout.addLayout(angle_layout)
        rotate_layout.addWidget(self.rotate_btn)

        # 缩放控制
        scale_group = QGroupBox("缩放变换")
        scale_layout = QVBoxLayout(scale_group)

        scale_slider_layout = QHBoxLayout()
        scale_slider_layout.addWidget(QLabel("缩放比例:") )
        self.scale_slider = QSlider(Qt.Horizontal)
        self.scale_slider.setRange(10, 300)  # 0.1 - 3.0
        self.scale_slider.setValue(100)  # 默认 1.0
        self.scale_value = QLabel("1.0")
        scale_slider_layout.addWidget(self.scale_slider)
        scale_slider_layout.addWidget(self.scale_value)

        self.scale_btn = QPushButton("执行缩放")

        scale_layout.addLayout(scale_slider_layout)
        scale_layout.addWidget(self.scale_btn)

        # 镜像控制
        mirror_group = QGroupBox("镜像变换")
        mirror_layout = QVBoxLayout(mirror_group)

        mirror_btn_layout = QHBoxLayout()
        self.flip_h_btn = QPushButton("水平镜像")
        self.flip_v_btn = QPushButton("垂直镜像")
        mirror_btn_layout.addWidget(self.flip_h_btn)
        mirror_btn_layout.addWidget(self.flip_v_btn)

        mirror_layout.addLayout(mirror_btn_layout)

        layout.addWidget(rotate_group)
        layout.addWidget(scale_group)
        layout.addWidget(mirror_group)
        layout.addStretch()

        tab_widget.addTab(tab, "几何变换")

    def create_filter_tab(self, tab_widget):
        """创建噪声与滤波选项卡"""
        tab = QWidget()
        layout = QVBoxLayout(tab)

        # 噪声添加组
        noise_group = QGroupBox("添加噪声")
        noise_layout = QVBoxLayout(noise_group)

        # 噪声类型选择
        noise_type_layout = QHBoxLayout()
        noise_type_layout.addWidget(QLabel("噪声类型:") )
        self.noise_combo = QComboBox()
        self.noise_combo.addItems(["高斯噪声", "椒盐噪声"])
        noise_type_layout.addWidget(self.noise_combo)

        # 噪声参数
        noise_param_layout = QHBoxLayout()
        noise_param_layout.addWidget(QLabel("噪声强度:") )
        self.noise_slider = QSlider(Qt.Horizontal)
        self.noise_slider.setRange(1, 100)
        self.noise_slider.setValue(10)
        self.noise_value = QLabel("0.1")
        noise_param_layout.addWidget(self.noise_slider)
        noise_param_layout.addWidget(self.noise_value)

        self.add_noise_btn = QPushButton("添加噪声")

        noise_layout.addLayout(noise_type_layout)
        noise_layout.addLayout(noise_param_layout)
        noise_layout.addWidget(self.add_noise_btn)

        # 空域滤波组
        spatial_group = QGroupBox("空域滤波")
        spatial_layout = QVBoxLayout(spatial_group)

        # 滤波器选择
        self.mean_filter_radio = QRadioButton("均值滤波")
        self.median_filter_radio = QRadioButton("中值滤波")
        self.gaussian_filter_radio = QRadioButton("高斯滤波")
        self.mean_filter_radio.setChecked(True)

        # 核大小选择
        kernel_layout = QHBoxLayout()
        kernel_layout.addWidget(QLabel("核大小:") )
        self.kernel_combo = QComboBox()
        self.kernel_combo.addItems(["3×3", "5×5", "7×7", "9×9"])
        self.kernel_combo.setCurrentIndex(0)
        kernel_layout.addWidget(self.kernel_combo)

        self.spatial_filter_btn = QPushButton("执行空域滤波")

        spatial_layout.addWidget(self.mean_filter_radio)
        spatial_layout.addWidget(self.median_filter_radio)
        spatial_layout.addWidget(self.gaussian_filter_radio)
        spatial_layout.addLayout(kernel_layout)
        spatial_layout.addWidget(self.spatial_filter_btn)

        # 频域滤波组
        freq_group = QGroupBox("频域滤波")
        freq_layout = QVBoxLayout(freq_group)

        # 滤波器选择
        self.ideal_lp_radio = QRadioButton("理想低通")
        self.ideal_hp_radio = QRadioButton("理想高通")
        self.butter_lp_radio = QRadioButton("巴特沃斯低通")
        self.butter_hp_radio = QRadioButton("巴特沃斯高通")
        self.ideal_lp_radio.setChecked(True)

        # 截止频率
        cutoff_layout = QHBoxLayout()
        cutoff_layout.addWidget(QLabel("截止频率:") )
        self.cutoff_slider = QSlider(Qt.Horizontal)
        self.cutoff_slider.setRange(1, 50)
        self.cutoff_slider.setValue(10)
        self.cutoff_value = QLabel("0.1")
        cutoff_layout.addWidget(self.cutoff_slider)
        cutoff_layout.addWidget(self.cutoff_value)

        self.freq_filter_btn = QPushButton("执行频域滤波")

        freq_layout.addWidget(self.ideal_lp_radio)
        freq_layout.addWidget(self.ideal_hp_radio)
        freq_layout.addWidget(self.butter_lp_radio)
        freq_layout.addWidget(self.butter_hp_radio)
        freq_layout.addLayout(cutoff_layout)
        freq_layout.addWidget(self.freq_filter_btn)

        layout.addWidget(noise_group)
        layout.addWidget(spatial_group)
        layout.addWidget(freq_group)
        layout.addStretch()

        tab_widget.addTab(tab, "噪声与滤波")

    def create_edge_tab(self, tab_widget):
        """创建边缘提取选项卡"""
        tab = QWidget()
        layout = QVBoxLayout(tab)

        # 边缘检测按钮组
        edge_group = QGroupBox("边缘检测算子")
        edge_layout = QVBoxLayout(edge_group)

        # 创建四个边缘检测按钮
        self.roberts_btn = QPushButton("Roberts算子")
        self.prewitt_btn = QPushButton("Prewitt算子")
        self.sobel_btn = QPushButton("Sobel算子")
        self.laplacian_btn = QPushButton("Laplacian算子")

        # 设置按钮样式
        for btn in [self.roberts_btn, self.prewitt_btn, self.sobel_btn, self.laplacian_btn]:
            btn.setMinimumHeight(40)

        edge_layout.addWidget(self.roberts_btn)
        edge_layout.addWidget(self.prewitt_btn)
        edge_layout.addWidget(self.sobel_btn)
        edge_layout.addWidget(self.laplacian_btn)

        layout.addWidget(edge_group)
        layout.addStretch()

        tab_widget.addTab(tab, "边缘提取")

    def create_target_extraction_tab(self, tab_widget):
        """创建目标提取选项卡"""
        tab = QWidget()
        layout = QVBoxLayout(tab)

        # 目标提取操作组
        target_group = QGroupBox("目标提取操作")
        target_layout = QVBoxLayout(target_group)

        # 加载背景图按钮
        self.load_bg_btn = QPushButton("加载背景图")
        self.load_bg_btn.setMinimumHeight(40)

        # 加载目标图按钮
        self.load_target_btn = QPushButton("加载目标图")
        self.load_target_btn.setMinimumHeight(40)

        # 执行提取按钮
        self.extract_btn = QPushButton("执行目标提取")
        self.extract_btn.setMinimumHeight(40)
        self.extract_btn.setStyleSheet("QPushButton { font-weight: bold; background-color: #4CAF50; color: white; }")

        # 状态标签
        self.bg_status_label = QLabel("背景图: 未加载")
        self.target_status_label = QLabel("目标图: 未加载")

        target_layout.addWidget(self.load_bg_btn)
        target_layout.addWidget(self.bg_status_label)
        target_layout.addWidget(self.load_target_btn)
        target_layout.addWidget(self.target_status_label)
        target_layout.addWidget(self.extract_btn)

        layout.addWidget(target_group)
        layout.addStretch()

        tab_widget.addTab(tab, "附加：目标提取")

    def create_right_panel(self):
        """创建右侧图像显示面板"""
        panel = QWidget()
        layout = QVBoxLayout(panel)

        # 图像显示区域
        image_group = QGroupBox("图像处理结果")
        image_layout = QVBoxLayout(image_group)

        # 图像显示区（上下两部分）
        image_display_layout = QVBoxLayout()

        # 上半部分：原图和结果图
        image_row_layout = QHBoxLayout()

        # 原图显示
        original_group = QGroupBox("原图")
        original_layout = QVBoxLayout(original_group)
        self.original_label = QLabel("请打开图像文件")
        self.original_label.setAlignment(Qt.AlignCenter)
        self.original_label.setMinimumSize(300, 200)
        self.original_label.setStyleSheet("QLabel { background-color: #f0f0f0; border: 1px solid #ccc; }")
        original_layout.addWidget(self.original_label)

        # 结果图显示
        result_group = QGroupBox("处理后结果")
        result_layout = QVBoxLayout(result_group)
        self.result_label = QLabel("处理结果将显示在这里")
        self.result_label.setAlignment(Qt.AlignCenter)
        self.result_label.setMinimumSize(300, 200)
        self.result_label.setStyleSheet("QLabel { background-color: #f0f0f0; border: 1px solid #ccc; }")
        result_layout.addWidget(self.result_label)

        image_row_layout.addWidget(original_group)
        image_row_layout.addWidget(result_group)

        # 下半部分：直方图显示区域
        hist_group = QGroupBox("直方图显示")
        hist_layout = QVBoxLayout(hist_group)
        self.hist_widget = QWidget()
        self.hist_widget.setMinimumSize(600, 200)
        self.hist_widget.setStyleSheet("QWidget { background-color: #f8f8f8; border: 1px solid #ddd; }")
        hist_layout.addWidget(self.hist_widget)

        image_display_layout.addLayout(image_row_layout)
        image_display_layout.addWidget(hist_group)

        image_layout.addLayout(image_display_layout)
        layout.addWidget(image_group)

        return panel

    def display_image(self, image, label):
        """
        在指定的 QLabel 中显示图像

        Args:
            image: 要显示的图像 (numpy.ndarray)
            label: 目标 QLabel
        """
        if image is None:
            return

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

    def clear_histogram(self):
        """清空直方图显示区域"""
        # 移除直方图部件中的所有子部件
        for i in reversed(range(self.hist_widget.layout().count())):
            widget = self.hist_widget.layout().itemAt(i).widget()
            if widget is not None:
                widget.setParent(None)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())