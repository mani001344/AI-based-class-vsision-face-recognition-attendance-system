import os
import cv2
import numpy as np
from PIL import Image

def TrainImage(haarcasecade_path, trainimage_path, trainimagelabel_path, message, text_to_speech):
    # Ensure the recognizer is available (requires opencv-contrib-python)
    try:
        recognizer = cv2.face.LBPHFaceRecognizer_create()
    except AttributeError:
        error_msg = "Error: LBPH module not found. Install with: pip install opencv-contrib-python"
        print(error_msg)
        return

    # Detector is initialized but not strictly used in training unless you crop on the fly
    # detector = cv2.CascadeClassifier(haarcasecade_path) 

    faces, Ids = getImagesAndLables(trainimage_path)
    
    if len(faces) == 0:
        res = "No images found to train."
        message.configure(text=res)
        text_to_speech(res)
        return

    recognizer.train(faces, np.array(Ids))
    recognizer.save(trainimagelabel_path)
    
    res = "Image Trained successfully"
    message.configure(text=res)
    text_to_speech(res)


def getImagesAndLables(path):
    # Use os.walk to find all images in subdirectories safely
    image_paths = []
    for root, dirs, files in os.walk(path):
        for file in files:
            if file.lower().endswith(('.png', '.jpg', '.jpeg')):
                image_paths.append(os.path.join(root, file))

    faces = []
    Ids = []
    
    for path in image_paths:
        try:
            # Convert to grayscale
            pilImage = Image.open(path).convert("L")
            imageNp = np.array(pilImage, "uint8")
            
            # Extract ID from filename (Assumes format: name_ID_number.jpg)
            filename = os.path.split(path)[-1]
            parts = filename.split("_")
            
            if len(parts) > 1:
                # Taking the second part as the ID
                Id = int(parts[1])
                faces.append(imageNp)
                Ids.append(Id)
            else:
                print(f"Skipping file {filename}: No ID found in name.")
                
        except Exception as e:
            print(f"Could not process {path}: {e}")
            
    return faces, Ids