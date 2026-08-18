import cv2
import numpy as np
import os
import time
import mediapipe as mp
import pyttsx3
from keras.models import load_model
from keras.layers import InputLayer
from keras.initializers import Orthogonal
from def_function import standard_sentence

mp_holistic = mp.solutions.holistic # Holistic model
mp_drawing = mp.solutions.drawing_utils # Drawing utilities

def mediapipe_detection(image, model):
    image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB) # COLOR CONVERSION BGR 2 RGB
    image.flags.writeable = False                  # Image is no longer writeable
    results = model.process(image)                 # Make prediction
    image.flags.writeable = True                   # Image is now writeable 
    image = cv2.cvtColor(image, cv2.COLOR_RGB2BGR) # COLOR COVERSION RGB 2 BGR
    return image, results

def draw_landmarks(image, results):
    mp_drawing.draw_landmarks(image, results.left_hand_landmarks, mp_holistic.HAND_CONNECTIONS) # Draw left hand connections
    mp_drawing.draw_landmarks(image, results.right_hand_landmarks, mp_holistic.HAND_CONNECTIONS) # Draw right hand connections

def draw_styled_landmarks(image, results):
    # Draw left hand connections
    mp_drawing.draw_landmarks(image, results.left_hand_landmarks, mp_holistic.HAND_CONNECTIONS, 
                             mp_drawing.DrawingSpec(color=(121,22,76), thickness=2, circle_radius=4), 
                             mp_drawing.DrawingSpec(color=(121,44,250), thickness=2, circle_radius=2)) 
    # Draw right hand connections  
    mp_drawing.draw_landmarks(image, results.right_hand_landmarks, mp_holistic.HAND_CONNECTIONS, 
                             mp_drawing.DrawingSpec(color=(245,117,66), thickness=2, circle_radius=4), 
                             mp_drawing.DrawingSpec(color=(245,66,230), thickness=2, circle_radius=2))

def extract_keypoints(results):
    lh = np.array([[res.x, res.y, res.z] for res in results.left_hand_landmarks.landmark]).flatten() if results.left_hand_landmarks else np.zeros(21*3)
    rh = np.array([[res.x, res.y, res.z] for res in results.right_hand_landmarks.landmark]).flatten() if results.right_hand_landmarks else np.zeros(21*3)
    return np.concatenate([lh, rh])  

# Initialize text-to-speech engine
text_speech = pyttsx3.init()
text_speech.setProperty('rate', 130)
    
# Actions that we try to detect
# Define the file name
filename = "Word_Structure\\words.txt"

# Read the words from the file
with open(filename, "r") as file:
    words = file.read().splitlines()

# Convert the list of words to a NumPy array
actions = np.array(words)

# Specify the path to your saved model
model_path = "words.h5"

# Patch legacy batch_shape parameter from older Keras
orig_init = InputLayer.__init__
def custom_init(self, *args, **kwargs):
    if 'batch_shape' in kwargs:
        kwargs['batch_input_shape'] = kwargs.pop('batch_shape')
    orig_init(self, *args, **kwargs)

InputLayer.__init__ = custom_init

# Load the model with custom object mapping for the legacy initializer
model = load_model(
    model_path,
    compile=False,
    custom_objects={'OrthogonalInitializer': Orthogonal}
)

# 1. New detection variables
sequence = []
sentence = []
message = []
word = []
threshold = 0.8

cap = cv2.VideoCapture(0)

# Set mediapipe model 
with mp_holistic.Holistic(min_detection_confidence=0.5, min_tracking_confidence=0.5) as holistic:
    while cap.isOpened():   
            
        # Read feed
        ret, frame = cap.read()

        # Make detections
        image, results = mediapipe_detection(frame, holistic)
        print(results)
        
        # Draw landmarks
        draw_styled_landmarks(image, results)
        
        # 2. Prediction logic
        keypoints = extract_keypoints(results)
        formatted_keypoints = str(keypoints[:3]) + ' ... ' + str(keypoints[-3:])
        print(formatted_keypoints)
        
        if not all(coord == 0 for coord in keypoints):
            sequence.append(keypoints)
        sequence = sequence[-30:]
        
        if len(sequence) == 30:
            res = model.predict(np.expand_dims(sequence, axis=0))[0]
            print(actions[np.argmax(res)])
            sequence = []
            
            #3. Viz logic
            if res[np.argmax(res)] > threshold: #if the prediction point is over than threshold value
                if len(sentence) > 0: # if the sentence has 1 word or more
                    if actions[np.argmax(res)] != sentence[-1]: #if the action currently detected is not the previous action detected
                        
                        if len(actions[np.argmax(res)]) > 1:
                            sentence.append(actions[np.argmax(res)])
                        else:
                            if actions[np.argmax(res)] not in ["i","_"]:
                                word.append(actions[np.argmax(res)])
                            elif actions[np.argmax(res)] == "i":
                                sentence.append(actions[np.argmax(res)])
                                word.append(actions[np.argmax(res)])
                            elif actions[np.argmax(res)] == "_":
                                sentence.append(word)
                                word = ''
                            elif actions[np.argmax(res)] == "<":
                                word.pop()
                            elif actions[np.argmax(res)] == "*":
                                detected_standard_sentence = sentence
                                message.append(detected_standard_sentence)
                                message = message[-1:]
                                text_speech.say(detected_standard_sentence)
                                text_speech.runAndWait()
                                detected_standard_sentence = ''  # Clear detected_standard_sentence
                                sentence = []  # Reset sentence to an empty list
                                
                                               
                        detected_standard_sentence = standard_sentence(sentence)
                        detected_standard_sentence
                        if detected_standard_sentence:
                            message.append(detected_standard_sentence)
                            message = message[-1:]
                            text_speech.say(detected_standard_sentence)
                            text_speech.runAndWait()
                            detected_standard_sentence = ''  # Clear detected_standard_sentence
                            sentence = []  # Reset sentence to an empty list
                else:
                    sentence.append(actions[np.argmax(res)])
                    detected_standard_sentence = standard_sentence(sentence)
                    detected_standard_sentence
                    if detected_standard_sentence:
                        message.append(detected_standard_sentence)
                        message = message[-1:]
                        text_speech.say(detected_standard_sentence)
                        text_speech.runAndWait()
                        detected_standard_sentence = ''  # Clear detected_standard_sentence
                        sentence = []  # Reset sentence to an empty list

            if len(sentence) > 10: 
                sentence = sentence[-10:]
                            
        cv2.rectangle(image, (0,0), (640, 20), (245, 117, 16), -1)
        cv2.putText(image, ' '.join(sentence), (3,14), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1, cv2.LINE_AA)
        cv2.rectangle(image, (0,20), (640, 60), (117, 225, 16), -1)
        cv2.putText(image, ' '.join(message), (3,50), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2, cv2.LINE_AA)
        
        # Show to screen
        cv2.imshow('OpenCV Feed', image)

        # Break gracefully
        if cv2.waitKey(10) & 0xFF == ord('q'):
            break
    cap.release()
    cv2.destroyAllWindows()