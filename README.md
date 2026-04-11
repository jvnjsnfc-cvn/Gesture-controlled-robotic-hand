# Gesture-controlled-robotic-hand
A low-cost, gesture-controlled robotic hand using Python, MediaPipe, and Arduino for real-time human-robot interaction.
# AI-Integrated Humanoid Robotic Hand

A low-cost, gesture-controlled five-finger robotic hand prototype designed for real-time human-robot interaction. This project uses computer vision and an Arduino-based actuation system to mirror human hand movements.

## Technical Synopsis
This project implements a hybrid architecture to achieve teleoperation without the need for expensive data gloves. 

* **The Vision Layer:** Uses a smartphone as a wireless IP camera (via DroidCam) to feed a live video stream to the host computer.
* **The AI Engine:** Employs **MediaPipe** for 21-point hand landmark detection. Python scripts process spatial coordinates to calculate finger states.
* **The Hardware Layer:** An **Arduino Uno R3** receives commands via Serial communication and controls 5x servo motors to replicate the detected gestures.

## Features
- **Real-time Tracking:** Low-latency gesture mirroring.
- **Touchless Control:** No wearable sensors required; operates entirely via camera input.
- **Modular Design:** Built with an aluminum/cardboard hybrid chassis for strength and lightweight operation.

## Requirements
To run this project, you will need:
- **Python 3.x**
- **Libraries:** `opencv-python`, `mediapipe`, `pyserial`
- **Hardware:** Arduino Uno R3, 5x Servo Motors, USB Cable, and a smartphone (for DroidCam).

## Installation
1. Clone this repository:
   ```bash
   git clone [https://github.com/jvnjsnfc-cvn/https://github.com/jvnjsnfc-cvn/Gesture-controlled-robotic-hand.git](https:/jvnjsnfc-cvn/github.com//Gesture-controlled-robotic-hand.git)
Sample video: [file:///D:/PyCharmMiscProject/Hand%20Tracking%20Video2.mp4]
