# -*- coding: utf-8 -*-
"""
图像处理工具类
提供常用的数字图像处理方法，支持中文路径的图像读写
作者：资深计算机视觉工程师
日期：2026年4月
"""

import numpy as np
import cv2
from typing import Tuple, Optional, Union


class ImageProcessor:
    """
    图像处理核心算法类
    提供灰度直方图、直方图均衡化、几何变换、空域滤波、频域滤波等处理方法
    """

    @staticmethod
    def safe_imread(image_path: str) -> np.ndarray:
        """
        安全的图像读取方法，支持包含中文的路径

        Args:
            image_path: 图像文件路径

        Returns:
            读取的图像数组 (numpy.ndarray)

        Raises:
            FileNotFoundError: 文件不存在时抛出
            ValueError: 图像读取失败时抛出
        """
        try:
            # 使用 np.fromfile 和 cv2.imdecode 解决中文路径问题
            image_data = np.fromfile(image_path, dtype=np.uint8)
            if image_data.size == 0:
                raise FileNotFoundError(f"无法读取文件: {image_path}")

            image = cv2.imdecode(image_data, cv2.IMREAD_UNCHANGED)
            if image is None:
                raise ValueError(f"图像解码失败: {image_path}")

            return image
        except Exception as e:
            raise type(e)(f"读取图像失败 {image_path}: {str(e)}")

    @staticmethod
    def safe_imwrite(image_path: str, image: np.ndarray) -> bool:
        """
        安全的图像保存方法，支持包含中文的路径

        Args:
            image_path: 保存路径
            image: 要保存的图像数组

        Returns:
            保存成功返回 True，失败返回 False
        """
        try:
            # 获取文件扩展名确定编码格式
            ext = image_path.split('.')[-1].lower()
            if ext in ['jpg', 'jpeg']:
                encode_param = [int(cv2.IMWRITE_JPEG_QUALITY), 95]
                result, encoded_image = cv2.imencode('.jpg', image, encode_param)
            elif ext == 'png':
                encode_param = [int(cv2.IMWRITE_PNG_COMPRESSION), 3]
                result, encoded_image = cv2.imencode('.png', image, encode_param)
            else:
                # 默认使用PNG格式
                result, encoded_image = cv2.imencode('.png', image)

            if result:
                # 使用 np.tofile 解决中文路径问题
                encoded_image.tofile(image_path)
                return True
            else:
                return False
        except Exception as e:
            print(f"保存图像失败 {image_path}: {str(e)}")
            return False

    @staticmethod
    def calculate_histogram(image: np.ndarray) -> np.ndarray:
        """
        计算灰度直方图数据

        Args:
            image: 输入图像 (彩色或灰度)

        Returns:
            256维的直方图频数数组
        """
        # 如果是彩色图像，转换为灰度
        if len(image.shape) == 3:
            gray_image = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        else:
            gray_image = image.copy()

        # 计算直方图
        hist = cv2.calcHist([gray_image], [0], None, [256], [0, 256])
        return hist.flatten()

    @staticmethod
    def histogram_equalization(image: np.ndarray) -> np.ndarray:
        """
        灰度直方图均衡化

        Args:
            image: 输入图像

        Returns:
            均衡化后的图像
        """
        # 如果是彩色图像，转换为灰度
        if len(image.shape) == 3:
            gray_image = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        else:
            gray_image = image.copy()

        # 直方图均衡化
        equalized = cv2.equalizeHist(gray_image)
        return equalized

    @staticmethod
    def histogram_matching(source_image: np.ndarray, reference_image: np.ndarray) -> np.ndarray:
        """
        直方图规定化（匹配）

        Args:
            source_image: 源图像
            reference_image: 参考图像

        Returns:
            直方图匹配后的图像
        """
        # 转换为灰度图像
        if len(source_image.shape) == 3:
            source_gray = cv2.cvtColor(source_image, cv2.COLOR_BGR2GRAY)
        else:
            source_gray = source_image.copy()

        if len(reference_image.shape) == 3:
            reference_gray = cv2.cvtColor(reference_image, cv2.COLOR_BGR2GRAY)
        else:
            reference_gray = reference_image.copy()

        # 计算源图像和参考图像的累积直方图
        source_hist = cv2.calcHist([source_gray], [0], None, [256], [0, 256])
        reference_hist = cv2.calcHist([reference_gray], [0], None, [256], [0, 256])

        # 计算累积分布函数
        source_cdf = source_hist.cumsum()
        source_cdf_normalized = source_cdf / source_cdf[-1]

        reference_cdf = reference_hist.cumsum()
        reference_cdf_normalized = reference_cdf / reference_cdf[-1]

        # 创建映射表
        mapping = np.zeros(256, dtype=np.uint8)

        for i in range(256):
            # 找到参考图像中最接近的累积概率值
            min_diff = float('inf')
            target_value = 0

            for j in range(256):
                diff = abs(source_cdf_normalized[i] - reference_cdf_normalized[j])
                if diff < min_diff:
                    min_diff = diff
                    target_value = j

            mapping[i] = target_value

        # 应用映射
        matched_image = cv2.LUT(source_gray, mapping)
        return matched_image

    @staticmethod
    def contrast_enhancement(image: np.ndarray, method: str = 'linear',
                           alpha: float = 1.0, beta: float = 0,
                           gamma: float = 1.0) -> np.ndarray:
        """
        图像对比度增强

        Args:
            image: 输入图像
            method: 增强方法 ('linear' 或 'gamma')
            alpha: 线性变换的增益系数
            beta: 线性变换的偏置
            gamma: Gamma校正的gamma值

        Returns:
            增强后的图像
        """
        result = image.copy().astype(np.float32)

        if method == 'linear':
            # 线性变换: output = alpha * input + beta
            result = alpha * result + beta
        elif method == 'gamma':
            # Gamma校正: output = (input/255)^gamma * 255
            result = np.power(result / 255.0, gamma) * 255.0
        else:
            raise ValueError("method 必须是 'linear' 或 'gamma'")

        # 确保值在有效范围内
        result = np.clip(result, 0, 255).astype(np.uint8)
        return result

    @staticmethod
    def geometric_transform(image: np.ndarray, operation: str,
                          scale: float = 1.0, angle: float = 0.0) -> np.ndarray:
        """
        几何变换

        Args:
            image: 输入图像
            operation: 变换类型 ('scale', 'rotate', 'flip_h', 'flip_v')
            scale: 缩放比例
            angle: 旋转角度（度）

        Returns:
            变换后的图像
        """
        height, width = image.shape[:2]

        if operation == 'scale':
            # 缩放
            new_width = int(width * scale)
            new_height = int(height * scale)
            result = cv2.resize(image, (new_width, new_height), interpolation=cv2.INTER_LINEAR)

        elif operation == 'rotate':
            # 旋转
            center = (width // 2, height // 2)
            rotation_matrix = cv2.getRotationMatrix2D(center, angle, 1.0)
            result = cv2.warpAffine(image, rotation_matrix, (width, height))

        elif operation == 'flip_h':
            # 水平镜像
            result = cv2.flip(image, 1)

        elif operation == 'flip_v':
            # 垂直镜像
            result = cv2.flip(image, 0)

        else:
            raise ValueError("operation 必须是 'scale', 'rotate', 'flip_h' 或 'flip_v'")

        return result

    @staticmethod
    def add_noise(image: np.ndarray, noise_type: str,
                 mean: float = 0, var: float = 0.01,
                 salt_ratio: float = 0.05) -> np.ndarray:
        """
        图像加噪

        Args:
            image: 输入图像
            noise_type: 噪声类型 ('gaussian' 或 'salt_pepper')
            mean: 高斯噪声的均值
            var: 高斯噪声的方差
            salt_ratio: 椒盐噪声的噪声比例

        Returns:
            加噪后的图像
        """
        result = image.copy().astype(np.float32)

        if noise_type == 'gaussian':
            # 高斯噪声
            sigma = var ** 0.5
            gaussian_noise = np.random.normal(mean, sigma, image.shape)
            result = result + gaussian_noise

        elif noise_type == 'salt_pepper':
            # 椒盐噪声
            height, width = image.shape[:2]
            num_pixels = height * width

            # 添加盐噪声（白色）
            num_salt = int(num_pixels * salt_ratio)
            salt_coords = [np.random.randint(0, i - 1, num_salt) for i in image.shape[:2]]
            result[salt_coords[0], salt_coords[1]] = 255

            # 添加胡椒噪声（黑色）
            num_pepper = int(num_pixels * salt_ratio)
            pepper_coords = [np.random.randint(0, i - 1, num_pepper) for i in image.shape[:2]]
            result[pepper_coords[0], pepper_coords[1]] = 0

        else:
            raise ValueError("noise_type 必须是 'gaussian' 或 'salt_pepper'")

        # 确保值在有效范围内
        result = np.clip(result, 0, 255).astype(np.uint8)
        return result

    @staticmethod
    def spatial_filtering(image: np.ndarray, filter_type: str,
                        kernel_size: int = 3, sigma: float = 1.0) -> np.ndarray:
        """
        空域滤波

        Args:
            image: 输入图像
            filter_type: 滤波器类型 ('mean', 'median', 'gaussian')
            kernel_size: 卷积核大小（奇数）
            sigma: 高斯滤波的标准差

        Returns:
            滤波后的图像
        """
        # 确保kernel_size为奇数
        kernel_size = kernel_size if kernel_size % 2 == 1 else kernel_size + 1

        if filter_type == 'mean':
            # 均值滤波
            result = cv2.blur(image, (kernel_size, kernel_size))

        elif filter_type == 'median':
            # 中值滤波
            result = cv2.medianBlur(image, kernel_size)

        elif filter_type == 'gaussian':
            # 高斯滤波
            result = cv2.GaussianBlur(image, (kernel_size, kernel_size), sigma)

        else:
            raise ValueError("filter_type 必须是 'mean', 'median' 或 'gaussian'")

        return result

    @staticmethod
    def frequency_filtering(image: np.ndarray, filter_type: str,
                          cutoff_freq: float, order: int = 2) -> np.ndarray:
        """
        频域滤波

        Args:
            image: 输入图像
            filter_type: 滤波器类型 ('ideal_lp', 'ideal_hp', 'butterworth_lp', 'butterworth_hp')
            cutoff_freq: 截止频率 (0-0.5)
            order: 巴特沃斯滤波器的阶数

        Returns:
            滤波后的图像
        """
        # 转换为灰度图像
        if len(image.shape) == 3:
            gray_image = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        else:
            gray_image = image.copy()

        # 获取图像尺寸
        rows, cols = gray_image.shape
        crow, ccol = rows // 2, cols // 2

        # 创建频域滤波器
        y, x = np.ogrid[:rows, :cols]
        distance = np.sqrt((x - ccol)**2 + (y - crow)**2)
        max_distance = np.sqrt(ccol**2 + crow**2)
        normalized_distance = distance / max_distance

        if filter_type == 'ideal_lp':
            # 理想低通滤波器
            mask = normalized_distance <= cutoff_freq

        elif filter_type == 'ideal_hp':
            # 理想高通滤波器
            mask = normalized_distance > cutoff_freq

        elif filter_type == 'butterworth_lp':
            # 巴特沃斯低通滤波器
            mask = 1 / (1 + (normalized_distance / cutoff_freq)**(2*order))

        elif filter_type == 'butterworth_hp':
            # 巴特沃斯高通滤波器
            mask = 1 / (1 + (cutoff_freq / normalized_distance)**(2*order))
            mask[normalized_distance == 0] = 0  # 避免除零

        else:
            raise ValueError("filter_type 必须是 'ideal_lp', 'ideal_hp', 'butterworth_lp' 或 'butterworth_hp'")

        # 傅里叶变换
        f_transform = np.fft.fft2(gray_image)
        f_shift = np.fft.fftshift(f_transform)

        # 应用滤波器
        filtered_shift = f_shift * mask

        # 逆傅里叶变换
        f_ishift = np.fft.ifftshift(filtered_shift)
        img_back = np.fft.ifft2(f_ishift)
        result = np.abs(img_back).astype(np.uint8)

        return result

    @staticmethod
    def edge_detection(image: np.ndarray, operator: str) -> np.ndarray:
        """
        边缘提取

        Args:
            image: 输入图像
            operator: 算子类型 ('roberts', 'prewitt', 'sobel', 'laplacian')

        Returns:
            边缘图像
        """
        # 转换为灰度图像
        if len(image.shape) == 3:
            gray_image = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        else:
            gray_image = image.copy()

        if operator == 'roberts':
            # Roberts算子
            kernel_x = np.array([[1, 0], [0, -1]], dtype=np.float32)
            kernel_y = np.array([[0, 1], [-1, 0]], dtype=np.float32)

            grad_x = cv2.filter2D(gray_image, cv2.CV_32F, kernel_x)
            grad_y = cv2.filter2D(gray_image, cv2.CV_32F, kernel_y)

        elif operator == 'prewitt':
            # Prewitt算子
            kernel_x = np.array([[-1, 0, 1], [-1, 0, 1], [-1, 0, 1]], dtype=np.float32)
            kernel_y = np.array([[-1, -1, -1], [0, 0, 0], [1, 1, 1]], dtype=np.float32)

            grad_x = cv2.filter2D(gray_image, cv2.CV_32F, kernel_x)
            grad_y = cv2.filter2D(gray_image, cv2.CV_32F, kernel_y)

        elif operator == 'sobel':
            # Sobel算子
            grad_x = cv2.Sobel(gray_image, cv2.CV_32F, 1, 0, ksize=3)
            grad_y = cv2.Sobel(gray_image, cv2.CV_32F, 0, 1, ksize=3)

        elif operator == 'laplacian':
            # Laplacian算子
            result = cv2.Laplacian(gray_image, cv2.CV_32F, ksize=3)
            result = np.abs(result).astype(np.uint8)
            return result

        else:
            raise ValueError("operator 必须是 'roberts', 'prewitt', 'sobel' 或 'laplacian'")

        # 计算梯度幅值
        grad_magnitude = np.sqrt(grad_x**2 + grad_y**2)
        result = np.abs(grad_magnitude).astype(np.uint8)

        return result

    @staticmethod
    def target_extraction(background_image: np.ndarray, target_image: np.ndarray,
                         morph_kernel_size: int = 3) -> Tuple[np.ndarray, np.ndarray]:
        """
        目标提取

        Args:
            background_image: 背景图像
            target_image: 含有目标的图像
            morph_kernel_size: 形态学操作核大小

        Returns:
            (二值掩膜, 提取的目标图像)
        """
        # 转换为灰度图像进行差分
        if len(background_image.shape) == 3:
            bg_gray = cv2.cvtColor(background_image, cv2.COLOR_BGR2GRAY)
        else:
            bg_gray = background_image.copy()

        if len(target_image.shape) == 3:
            target_gray = cv2.cvtColor(target_image, cv2.COLOR_BGR2GRAY)
        else:
            target_gray = target_image.copy()

        # 图像差分（绝对差分）
        diff = cv2.absdiff(target_gray, bg_gray)

        # 二值化
        _, binary_mask = cv2.threshold(diff, 30, 255, cv2.THRESH_BINARY)

        # 形态学处理去除噪声
        kernel = np.ones((morph_kernel_size, morph_kernel_size), np.uint8)

        # 先开运算去除小噪点
        opening = cv2.morphologyEx(binary_mask, cv2.MORPH_OPEN, kernel)

        # 再闭运算填充空洞
        closing = cv2.morphologyEx(opening, cv2.MORPH_CLOSE, kernel)

        # 膨胀操作使边界更完整
        final_mask = cv2.dilate(closing, kernel, iterations=1)

        # 将掩膜转换为三通道以便进行按位与操作
        if len(target_image.shape) == 3:
            mask_3ch = cv2.cvtColor(final_mask, cv2.COLOR_GRAY2BGR)
            # 按位与提取目标
            extracted_target = cv2.bitwise_and(target_image, mask_3ch)
        else:
            extracted_target = cv2.bitwise_and(target_image, final_mask)

        return final_mask, extracted_target