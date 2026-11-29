import torch
import torch.nn as nn
import torchvision.models as models
from PIL import Image
from torchvision import transforms
import os
import glob
import json

transform = transforms.Compose([
    transforms.Resize(256),
    transforms.CenterCrop(224),
    transforms.ToTensor(),
    transforms.Normalize((0.5593, 0.4436, 0.3269), (0.2580, 0.2629, 0.2657))
])

def get_classes(json_file):
    with open(json_file, "r", encoding = "utf-8") as f:
        data = json.load(f)
    labels = []
    for item in data.get("images", []):
        file_name = item["file_name"]
        cls_name = file_name.rsplit('_', 1)[0]
        labels.append(cls_name)
    return sorted(list(set(labels)))

model = models.resnet50(weights = None)
num_ftrs = model.fc.in_features
model.fc = nn.Linear(num_ftrs, 101)
checkpoint = torch.load(r"/Users/j/Desktop/python_study/machine_learning/ResNet/transfer_food101/best.pth", map_location = "mps")
model.load_state_dict(checkpoint["model_state_dict"])
model.eval()

classes = get_classes(r"/Users/j/Desktop/python_study/machine_learning/ResNet/base_food101/Food101/test/test.json")

THRESHOLD = 0.5
def predict_folder(folder_path):
    img_paths = glob.glob(os.path.join(folder_path, "*"))

    for img_path in img_paths:
        filename = os.path.basename(img_path)

        try:
            img = Image.open(img_path).convert("RGB")
            img = transform(img).unsqueeze(0)

            with torch.no_grad():
                out = model(img)
                probs = torch.softmax(out, dim = 1)

                max_prob, pred = torch.max(probs, 1)
                max_prob_val = max_prob.item()
                pred = pred.item()

            class_name = classes[pred]

            if max_prob_val < THRESHOLD:
                result = f"未知类别(最接近：{class_name} , 最高概率仅为{max_prob_val * 100:.2f}%)"
            else:
                result = f"{class_name} (置信度：{max_prob_val * 100:.2f}%)"

            print(f"{filename:<20} | {result}")

        except Exception as e:
            print(f"{filename:<20} | 图片读取失败")

if __name__ == "__main__":
    test_folder = r"/Users/j/Desktop/python_study/machine_learning/ResNet/transfer_food101/predict_folder"
    predict_folder(test_folder)