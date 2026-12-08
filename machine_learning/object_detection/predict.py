import cv2
from ultralytics import YOLO


def main():
    model_path = "/Users/j/Desktop/python_study/machine_learning/object_detection/runs/cat_detector/weights/best.pt"

    model = YOLO(model_path)

    cap = cv2.VideoCapture(0)

    while True:
        ret, frame = cap.read()
        results = model.predict(frame, conf=0.5, stream=True)
        for r in results:
            annotated_frame = r.plot()

        cv2.imshow("Cat Detection - YOLOv8", annotated_frame)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()

if __name__ == '__main__':
    main()