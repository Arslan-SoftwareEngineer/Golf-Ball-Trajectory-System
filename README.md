# Golf Ball Trajectory Calculator ⛳

A networked application that uses Computer Vision to detect a golf ball's position and calculates the physical force and angle required to hit a target.

## 🚀 Features
* **Client-Server Architecture:** Decouples the UI/Detection logic from the Physics engine using TCP Sockets.
* **Computer Vision:** Uses **OpenCV (Hough Gradient Method)** to detect circular objects (golf balls) from a live camera feed.
* **Physics Engine:** Calculates trajectory variables (Force/Velocity & Angle) based on kinematic equations for projectile motion.
* **Dual Input Modes:** Supports both Manual Coordinate Entry and Live Camera Capture.
* **Interactive GUI:** Built with **PyQt5** for a seamless user experience.

## 🛠️ Tech Stack
* **Language:** Python 3
* **Networking:** Socket Programming (TCP/IP)
* **GUI:** PyQt5
* **Computer Vision:** OpenCV (`cv2`) & NumPy
* **Data Serialization:** JSON

## 📂 Project Structure
* `server.py`: The backend physics engine. Listens for coordinates, calculates trajectory, and returns the result.
* `gui.py`: The main frontend application. Handles camera input, ball detection, and displays results.
* `client.py`: A CLI (Command Line Interface) alternative for testing without the GUI.

## ⚙️ Installation & Usage

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Start the Server
The server handles the physics calculations. You must start this **first** so it can listen for incoming connections.

```bash
python3 server.py
```
### 3. Run the Application
```bash
python3 gui.py
```
