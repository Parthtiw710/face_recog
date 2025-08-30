import cv2
import numpy as np
from ultralytics import YOLO
from facenet_pytorch import InceptionResnetV1
import torch
import pickle
import os
from django.conf import settings

# Initialize YOLOv8 and FaceNet models
yolo_model = YOLO('yolov8n.pt')  # Use a pretrained YOLOv8 model (fine-tuned for faces if available)
facenet_model = InceptionResnetV1(pretrained='vggface2').eval()

def detect_faces(image_path):
    """Use YOLOv8 to detect faces and return bounding boxes."""
    image = cv2.imread(image_path)
    results = yolo_model(image)
    boxes = []
    for result in results:
        for box in result.boxes:
            if box.cls == 0:  # Assuming class 0 is for faces (adjust based on model)
                x1, y1, x2, y2 = map(int, box.xyxy[0])
                boxes.append((x1, y1, x2, y2))
    return boxes, image

def crop_face(image, box):
    """Crop face from image using bounding box."""
    x1, y1, x2, y2 = box
    face = image[y1:y2, x1:x2]
    face = cv2.resize(face, (160, 160))  # FaceNet expects 160x160
    return face

def get_embedding(face):
    """Generate 128D embedding using FaceNet."""
    face = cv2.cvtColor(face, cv2.COLOR_BGR2RGB)
    face = torch.tensor(face.transpose((2, 0, 1))).float() / 255.0
    face = face.unsqueeze(0)
    with torch.no_grad():
        embedding = facenet_model(face)
    return embedding.squeeze().numpy()

def train_model_function():
    """Generate and save face embeddings for all images."""
    known_embeddings = []
    known_names = []
    image_dir = os.path.join(settings.MEDIA_ROOT, 'images')
    for person in os.listdir(image_dir):
        person_dir = os.path.join(image_dir, person)
        if os.path.isdir(person_dir):
            for image_file in os.listdir(person_dir):
                image_path = os.path.join(person_dir, image_file)
                boxes, image = detect_faces(image_path)
                for box in boxes:
                    face = crop_face(image, box)
                    embedding = get_embedding(face)
                    known_embeddings.append(embedding)
                    known_names.append(person)
    with open(os.path.join(settings.MEDIA_ROOT, 'embeddings.pkl'), 'wb') as f:
        pickle.dump({'embeddings': known_embeddings, 'names': known_names}, f)

def recognize_faces2(image_path):
    """Recognize faces in an image by comparing embeddings."""
    with open(os.path.join(settings.MEDIA_ROOT, 'embeddings.pkl'), 'rb') as f:
        data = pickle.load(f)
    known_embeddings = data['embeddings']
    known_names = data['names']
    
    boxes, image = detect_faces(image_path)
    for box in boxes:
        face = crop_face(image, box)
        embedding = get_embedding(face)
        distances = [np.linalg.norm(embedding - known_emb) for known_emb in known_embeddings]
        min_distance = min(distances) if distances else float('inf')
        if min_distance < 0.6:  # Threshold for matching
            match_index = distances.index(min_distance)
            return known_names[match_index]
    return 'Unknown'