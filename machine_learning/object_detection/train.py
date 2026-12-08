#pip install labelme -i https://mirrors.tuna.tsinghua.edu.cn/pypi/web/simple some-package
#pip install labelme2yolo
#labelme2yolo --json_dir LabelMe JSON files folder path

from ultralytics import YOLO

def main():
    model = YOLO("yolov8n.pt")

    data_yaml_path = "/Users/j/Documents/object detection annotated dataset/cat/YOLODataset/dataset.yaml"
    save_project_dir = "/Users/j/Desktop/python_study/machine_learning/object_detection/runs"

    results = model.train(
        data = data_yaml_path,
        epochs = 50,
        imgsz = 640,
        batch = 8,
        device = "mps",
        project = save_project_dir,
        name = "cat_detector"
    )

    print(f"模型保存在{save_project_dir}/cat_detector/weights/best.pt")

if __name__ == '__main__':
    main()