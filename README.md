# Real-Time Sign Language & Action Recognition

## 1. How to Run the App

### Prerequisites
* Python 3.10
* Working webcam

### Step-by-Step Instructions

1. Clone the repository:
   ```bash
   git clone [https://github.com/](https://github.com/)<YOUR_GITHUB_USERNAME>/<YOUR_REPOSITORY_NAME>.git
   cd <YOUR_REPOSITORY_NAME>
   ```

2. Create and activate a virtual environment (Python 3.10):
   - **Windows:**

     PowerShell
     ```powershell
     py -3.10 -m venv venv
     .\venv\Scripts\activate
     ```

   - **macOS / Linux:**

     Bash
     ```bash
     python3.10 -m venv venv
     source venv/bin/activate
     ```

3. Install required dependencies:

   Bash
   ```bash
   pip install --upgrade pip
   pip install -r requirements.txt
   ```

4. Launch the application:

   Bash
   ```bash
   python action_detection.py
   ```

   *(Press* ***`q`*** *on your keyboard while focusing on the camera window to exit).*

### View my workshop team's video with my app in it:

Youtube Link: https://youtu.be/OSQeACU_djQ?si=ohgcWWHXruBs5mtv

## 2. App Explanation

This application uses **MediaPipe** to extract hand wireframe keypoints (landmarks) and a **TensorFlow** deep learning model to perform real-time sign language action recognition.

The model is trained on **16 different words**:

- hello
- thank you
- pardon
- there
- here
- toilet
- mall
- hotel
- restaurant
- taxi
- hospital
- how
- what
- where
- use
- go

### Interface Overview

When the webcam window opens, you will see two colored overlay boxes:

- **Blue Block:** Displays raw individual words recognized in real time whenever one of the 16 trained signs is detected.
- **Green Block:** Constructs a complete, grammatically structured sentence from the detected sequence of words and vocalizes it through automated text-to-speech.
  - *Example:* Detecting **where**, **toilet** (in the blue block) converts to **"Where is the toilet?"** (in the green block).
