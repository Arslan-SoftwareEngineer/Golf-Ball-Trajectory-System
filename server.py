import socket
import math
import json

# Constants for Physics Simulation
GRAVITY = 9.8  # Acceleration due to gravity in m/s^2

# Function to compute required force and angle
def compute_force_and_angle(start_x, start_y, target_x, target_y):
    delta_x = target_x - start_x  # Horizontal distance
    delta_y = target_y - start_y  # Vertical distance

    # Assuming the angle of 45 degrees gives optimal trajectory (simplified physics)
    angle = 45
    angle_rad = math.radians(angle)

    # Calculate required initial velocity using kinematic equations
    velocity = math.sqrt((GRAVITY * delta_x**2) / (2 * math.cos(angle_rad)**2 * (delta_y + delta_x * math.tan(angle_rad))))
    force = velocity  # Assuming force is proportional to velocity for simplicity

    return force, angle

# Server-side Socket Communication
def server_program():
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_socket.bind(('127.0.0.1', 65432))  # Localhost and port
    server_socket.listen(1)
    print("Server is running and waiting for connections...")

    while True:
        conn, addr = server_socket.accept()
        print(f"Connection from {addr}")

        try:
            # Receive data as JSON
            data = conn.recv(1024).decode()
            input_data = json.loads(data)
            
            start_x = input_data['start_x']
            start_y = input_data['start_y']
            target_x = input_data['target_x']
            target_y = input_data['target_y']

            print(f"Received: Start=({start_x}, {start_y}), Target=({target_x}, {target_y})")

            # Compute force and angle
            force, angle = compute_force_and_angle(start_x, start_y, target_x, target_y)

            # Send back results
            result = {"force": round(force, 2), "angle": round(angle, 2)}
            conn.send(json.dumps(result).encode())

        except (json.JSONDecodeError, KeyError, ValueError) as e:
            print(f"Error: Invalid input data. {e}")
            conn.send(json.dumps({"error": "Invalid input data"}).encode())

        finally:
            conn.close()

if __name__ == '__main__':
    server_program()
