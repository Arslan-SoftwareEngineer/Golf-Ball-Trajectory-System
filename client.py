import socket
import cv2
import numpy as np
import json

# Function to detect the ball's position
def detect_ball(frame):
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    circles = cv2.HoughCircles(gray, cv2.HOUGH_GRADIENT, 1, 20, param1=50, param2=30, minRadius=10, maxRadius=50)
    if circles is not None:
        circles = np.uint16(np.around(circles))
        for circle in circles[0, :]:
            x, y, radius = circle
            return x, y
    return None

# Function to capture a point using the camera
def capture_point(message):
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("Error: Cannot access the camera.")
        return None

    print(message)
    while True:
        ret, frame = cap.read()
        if not ret:
            print("Error: Cannot read from the camera.")
            break
        cv2.imshow("Frame", frame)

        if cv2.waitKey(1) & 0xFF == ord('s'):
            point = detect_ball(frame)
            if point:
                x, y = point
                cap.release()
                cv2.destroyAllWindows()
                return int(x), int(y)  # Convert to standard Python integers
            else:
                print("No ball detected. Try again.")

    cap.release()
    cv2.destroyAllWindows()
    return None

# Client-side program
def client_program():
    print("Step 1: Detect starting location of the ball.")
    start_position = capture_point("Point the camera at the ball and press 's' to capture.")
    if not start_position:
        print("Error: Could not detect ball position.")
        return

    start_x, start_y = start_position
    print(f"Ball detected at: ({start_x}, {start_y})")

    # Ask the user for target input method
    method = input("Do you want to provide the target manually? (yes/no): ").strip().lower()

    if method == "yes":
        direction = input("Enter the direction (right/left/forth/back): ").strip().lower()
        distance = float(input("Enter the distance from the starting point (in pixels): "))

        # Calculate target location based on direction
        if direction == "right":
            target_x, target_y = start_x + distance, start_y
        elif direction == "left":
            target_x, target_y = start_x - distance, start_y
        elif direction == "forth":
            target_x, target_y = start_x, start_y - distance
        elif direction == "back":
            target_x, target_y = start_x, start_y + distance
        else:
            print("Invalid direction entered.")
            return
    else:
        print("Step 2: Detect target location.")
        target_position = capture_point("Point the camera at the target location and press 's' to capture.")
        if not target_position:
            print("Error: Could not detect target position.")
            return
        target_x, target_y = target_position

    print(f"Target location: ({target_x}, {target_y})")

    # Send data to server
    client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    client_socket.connect(('127.0.0.1', 65432))  # Connect to the server

    data = {"start_x": start_x, "start_y": start_y, "target_x": target_x, "target_y": target_y}
    client_socket.send(json.dumps(data).encode())

    # Receive results from server
    result = client_socket.recv(1024).decode()
    result_data = json.loads(result)

    if "error" in result_data:
        print("Server Error:", result_data["error"])
    else:
        print(f"Calculated Force: {result_data['force']} N")
        print(f"Calculated Angle: {result_data['angle']} degrees")

    client_socket.close()

if __name__ == '__main__':
    client_program()
