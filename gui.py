import sys
import socket
import json
import cv2
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QPushButton, QLabel, QVBoxLayout, QLineEdit, QMessageBox, QWidget, QHBoxLayout
)
from PyQt5.QtCore import Qt


class GolfBallApp(QMainWindow):
    def __init__(self):
        super().__init__()

        # Window properties
        self.setWindowTitle("Golf Ball Trajectory Calculator")
        self.setGeometry(100, 100, 600, 400)

        # Main widget and layout
        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        self.layout = QVBoxLayout(self.central_widget)

        # Heading
        self.heading_label = QLabel("Choose Input Method")
        self.heading_label.setAlignment(Qt.AlignCenter)
        self.heading_label.setStyleSheet("font-size: 20px; font-weight: bold;")
        self.layout.addWidget(self.heading_label)

        # Manual Input Button
        self.manual_button = QPushButton("Manual Input")
        self.manual_button.clicked.connect(self.manual_input_screen)
        self.manual_button.setStyleSheet("background-color: lightblue; font-size: 16px;")
        self.layout.addWidget(self.manual_button)

        # Camera Input Button
        self.camera_button = QPushButton("Camera Input")
        self.camera_button.clicked.connect(self.camera_input_screen)
        self.camera_button.setStyleSheet("background-color: lightgreen; font-size: 16px;")
        self.layout.addWidget(self.camera_button)

    def manual_input_screen(self):
        self.manual_input_window = ManualInputWindow()
        self.manual_input_window.show()
        self.close()

    def camera_input_screen(self):
        self.camera_input_window = CameraInputWindow()
        self.camera_input_window.show()
        self.close()


class ManualInputWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        # Window properties
        self.setWindowTitle("Manual Input")
        self.setGeometry(100, 100, 600, 400)

        # Main widget and layout
        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        self.layout = QVBoxLayout(self.central_widget)

        # Input fields
        self.start_label = QLabel("Starting Location (x, y):")
        self.layout.addWidget(self.start_label)
        self.start_x = QLineEdit()
        self.start_x.setPlaceholderText("Enter starting X")
        self.layout.addWidget(self.start_x)
        self.start_y = QLineEdit()
        self.start_y.setPlaceholderText("Enter starting Y")
        self.layout.addWidget(self.start_y)

        self.target_label = QLabel("Target Location (x, y):")
        self.layout.addWidget(self.target_label)
        self.target_x = QLineEdit()
        self.target_x.setPlaceholderText("Enter target X")
        self.layout.addWidget(self.target_x)
        self.target_y = QLineEdit()
        self.target_y.setPlaceholderText("Enter target Y")
        self.layout.addWidget(self.target_y)

        # Buttons
        self.compute_button = QPushButton("Compute Force and Angle")
        self.compute_button.clicked.connect(self.compute)
        self.layout.addWidget(self.compute_button)

        self.back_button = QPushButton("Back")
        self.back_button.clicked.connect(self.go_back)
        self.layout.addWidget(self.back_button)

    def compute(self):
        try:
            start_x = float(self.start_x.text())
            start_y = float(self.start_y.text())
            target_x = float(self.target_x.text())
            target_y = float(self.target_y.text())

            result = self.send_to_server(start_x, start_y, target_x, target_y)
            if "error" in result:
                QMessageBox.critical(self, "Error", result["error"])
            else:
                QMessageBox.information(self, "Result", f"Force: {result['force']} N\nAngle: {result['angle']}°")
        except ValueError:
            QMessageBox.warning(self, "Invalid Input", "Please enter valid numeric values.")

    def send_to_server(self, start_x, start_y, target_x, target_y):
        client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        try:
            client_socket.connect(('127.0.0.1', 65432))
            data = {"start_x": start_x, "start_y": start_y, "target_x": target_x, "target_y": target_y}
            client_socket.send(json.dumps(data).encode())
            response = client_socket.recv(1024).decode()
            return json.loads(response)
        except Exception as e:
            return {"error": f"Connection error: {e}"}
        finally:
            client_socket.close()

    def go_back(self):
        self.main_window = GolfBallApp()
        self.main_window.show()
        self.close()


class CameraInputWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        # Window properties
        self.setWindowTitle("Camera Input")
        self.setGeometry(100, 100, 600, 400)

        # Main widget and layout
        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        self.layout = QVBoxLayout(self.central_widget)

        # Instructions
        self.label = QLabel("Point the camera at the ball and press 's' to capture.")
        self.label.setAlignment(Qt.AlignCenter)
        self.layout.addWidget(self.label)

        # Capture Button
        self.capture_button = QPushButton("Start Camera")
        self.capture_button.clicked.connect(self.start_camera)
        self.layout.addWidget(self.capture_button)

        # Back Button
        self.back_button = QPushButton("Back")
        self.back_button.clicked.connect(self.go_back)
        self.layout.addWidget(self.back_button)

    def start_camera(self):
        start_position = self.capture_point("Capture starting position (press 's').")
        if not start_position:
            QMessageBox.warning(self, "Warning", "Failed to detect the starting position.")
            return

        target_position = self.capture_point("Capture target position (press 's').")
        if not target_position:
            QMessageBox.warning(self, "Warning", "Failed to detect the target position.")
            return

        start_x, start_y = start_position
        target_x, target_y = target_position
        result = self.send_to_server(start_x, start_y, target_x, target_y)
        if "error" in result:
            QMessageBox.critical(self, "Error", result["error"])
        else:
            QMessageBox.information(self, "Result", f"Force: {result['force']} N\nAngle: {result['angle']}°")

    def capture_point(self, message):
        cap = cv2.VideoCapture(0)
        if not cap.isOpened():
            QMessageBox.critical(self, "Error", "Cannot access the camera.")
            return None

        QMessageBox.information(self, "Info", message)
        while True:
            ret, frame = cap.read()
            if not ret:
                QMessageBox.critical(self, "Error", "Cannot read from the camera.")
                break
            cv2.imshow("Camera", frame)
            if cv2.waitKey(1) & 0xFF == ord('s'):
                point = self.detect_ball(frame)
                cap.release()
                cv2.destroyAllWindows()
                return point

        cap.release()
        cv2.destroyAllWindows()
        return None

    def detect_ball(self, frame):
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        circles = cv2.HoughCircles(gray, cv2.HOUGH_GRADIENT, 1, 20, param1=50, param2=30, minRadius=10, maxRadius=50)
        if circles is not None:
            x, y, _ = circles[0][0]
            return int(x), int(y)
        return None

    def send_to_server(self, start_x, start_y, target_x, target_y):
        client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        try:
            client_socket.connect(('127.0.0.1', 65432))
            data = {"start_x": start_x, "start_y": start_y, "target_x": target_x, "target_y": target_y}
            client_socket.send(json.dumps(data).encode())
            response = client_socket.recv(1024).decode()
            return json.loads(response)
        except Exception as e:
            return {"error": f"Connection error: {e}"}
        finally:
            client_socket.close()

    def go_back(self):
        self.main_window = GolfBallApp()
        self.main_window.show()
        self.close()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = GolfBallApp()
    window.show()
    sys.exit(app.exec_())
