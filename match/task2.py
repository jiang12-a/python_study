# 图像清洗：使用 OpenCV 读取所有图片，将所有图片的尺寸统一缩放为 224x224 像素。
# 去噪处理：对图像使用高斯滤波（Gaussian Blur）去除噪点（核大小设为 3x3）。
# 特征提取：提取缩放后图像的 HOG（方向梯度直方图）特征，将其展平为一维数组。
# 数据划分：将数据集按照 8:2 的比例划分为训练集和验证集（随机种子设为 42），保存为 .npy 文件。


import os
import cv2
import numpy as np
import pandas as pd
from tqdm import tqdm
from sklearn.model_selection import train_test_split
from skimage.feature import hog


base_path = r"/Users/j/Desktop/python_study/match/face_dataset"
img_dir = os.path.join(base_path, "train")
csv_path = os.path.join(base_path, "train.csv")

SAMPLE_SIZE = 1000


def preprocess_images_and_extract_hog():
    df = pd.read_csv(csv_path)

    df = df.head(SAMPLE_SIZE)

    X_features = []
    y_labels = []

    for index, row in tqdm(df.iterrows(), total=len(df)):

        filename = str(row['id']) + ".jpg"  # 注意：有些数据集没后缀，如果是这样请把 ".jpg" 删掉
        filepath = os.path.join(img_dir, filename)
        label = row['age']

        # 步骤A：读取图片
        img = cv2.imread(filepath)
        if img is None:
            continue

        # 步骤B：统一缩放为 224x224
        img_resized = cv2.resize(img, (224, 224))

        #步骤C：去噪处理 (高斯滤波，核大小 3x3)
        img_denoised = cv2.GaussianBlur(img_resized, (3, 3), 0)

        # 步骤D：提取 HOG 特征
        # 提取 HOG 必须用灰度图
        img_gray = cv2.cvtColor(img_denoised, cv2.COLOR_BGR2GRAY)

        # 提取特征 (orientations, pixels_per_cell, cells_per_block 是常用默认值)
        features = hog(img_gray, orientations=9, pixels_per_cell=(8, 8),
                       cells_per_block=(2, 2), visualize=False)

        X_features.append(features)
        y_labels.append(label)

    # 转为 numpy 数组
    X_features = np.array(X_features)
    y_labels = np.array(y_labels)

    return X_features, y_labels


def split_and_save(X, y):
    # 随机种子设为 42，保证结果可复现
    X_train, X_val, y_train, y_val = train_test_split(X, y, test_size=0.2, random_state=42)

    print(f"训练集特征: {X_train.shape}, 训练集标签: {y_train.shape}")
    print(f"验证集特征: {X_val.shape}, 验证集标签: {y_val.shape}")

    np.save("X_train.npy", X_train)
    np.save("X_val.npy", X_val)
    np.save("y_train.npy", y_train)
    np.save("y_val.npy", y_val)


if __name__ == "__main__":
    X, y = preprocess_images_and_extract_hog()

    # 如果成功提取到了数据，再进行划分
    if len(X) > 0:
        split_and_save(X, y)
    else:
        print("没有提取到任何图片")