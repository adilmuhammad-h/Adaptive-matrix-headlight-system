# Adaptive Matrix Headlight System

## Project Overview
An intelligent vehicle lighting system that detects
oncoming vehicle headlights using an ESP32-CAM and
Python-based computer vision.

## Technologies Used
- ESP32
- ESP32-CAM
- Python
- OpenCV
- Image Processing
- GPIO and LED Control

## Working Principle
1. ESP32-CAM captures live video.
2. Python and OpenCV process the video stream.
3. Bright light sources are detected using image processing.
4. The system identifies the corresponding lighting zones.
5. ESP32 controls eight individual LEDs based on detection.

## Hardware Components
- ESP32 Development Board
- ESP32-CAM
- LEDs
- Transistors
- Resistors

## Features
- Real-time image processing
- Eight-zone headlight control
- Automatic light detection
- Embedded hardware integration

## Future Improvements
- Real-time vehicle detection using AI
- Improved detection in different lighting conditions
- Automotive-grade implementation
