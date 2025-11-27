try:
    import face_recognition as fr
    HAS_FACE_RECOGNITION = True
except ModuleNotFoundError:
    fr = None
    HAS_FACE_RECOGNITION = False
import cv2
import numpy as np
import os

class FaceRecognizer:
    def __init__(self, known_faces_dir='known_faces'):
        self.known_faces_dir = known_faces_dir
        self.known_face_encodings = []
        self.known_face_names = []
        self.load_known_faces()
    
    def load_known_faces(self):
        """Load known faces from the directory"""
        if not os.path.exists(self.known_faces_dir):
            os.makedirs(self.known_faces_dir)
            print(f"ℹ️  Created {self.known_faces_dir} directory.")
            return
        
        self.known_face_encodings = []
        self.known_face_names = []
        
        for filename in os.listdir(self.known_faces_dir):
            if filename.lower().endswith(('.png', '.jpg', '.jpeg')):
                image_path = os.path.join(self.known_faces_dir, filename)
                
                try:
                    if not HAS_FACE_RECOGNITION:
                        raise ModuleNotFoundError("External package 'face_recognition' not installed. See README for install instructions.")

                    # Load image using face_recognition
                    image = fr.load_image_file(image_path)
                    
                    # Get face encodings - CORRECTED METHOD
                    face_encodings = fr.face_encodings(image)
                    
                    if len(face_encodings) > 0:
                        self.known_face_encodings.append(face_encodings[0])
                        # Use filename without extension as name
                        name = os.path.splitext(filename)[0]
                        self.known_face_names.append(name)
                        print(f"✅ Loaded face: {name}")
                    else:
                        print(f"❌ No face found in {filename}")
                        
                except Exception as e:
                    print(f"❌ Error loading {filename}: {e}")
    
    def is_person_registered(self, name):
        """Check if a person is already registered"""
        return name in self.known_face_names
    
    def recognize_faces(self, frame, tolerance=0.6):
        """Recognize faces in a frame"""
        try:
            # Resize frame for faster processing
            small_frame = cv2.resize(frame, (0, 0), fx=0.25, fy=0.25)
            rgb_small_frame = np.ascontiguousarray(small_frame[:, :, ::-1])
            
            # Find all face locations and encodings
            if not HAS_FACE_RECOGNITION:
                raise ModuleNotFoundError("External package 'face_recognition' not installed. See README for install instructions.")

            face_locations = fr.face_locations(rgb_small_frame)
            face_encodings = fr.face_encodings(rgb_small_frame, face_locations)
            
            recognized_faces = []
            
            for face_encoding, face_location in zip(face_encodings, face_locations):
                # Compare with known faces
                matches = fr.compare_faces(
                    self.known_face_encodings, face_encoding, tolerance=tolerance
                )
                name = "Unknown"
                confidence = 0
                
                # Use the known face with the smallest distance
                if self.known_face_encodings:  # Check if list is not empty
                    face_distances = fr.face_distance(
                        self.known_face_encodings, face_encoding
                    )
                    
                    if len(face_distances) > 0:
                        best_match_index = np.argmin(face_distances)
                        confidence = 1 - face_distances[best_match_index]
                        
                        if matches[best_match_index] and confidence > 0.6:
                            name = self.known_face_names[best_match_index]
                
                # Scale face locations back to original size
                top, right, bottom, left = face_location
                top *= 4
                right *= 4
                bottom *= 4
                left *= 4
                
                recognized_faces.append({
                    'name': name,
                    'location': (top, right, bottom, left),
                    'confidence': confidence
                })
            
            return recognized_faces
            
        except Exception as e:
            print(f"❌ Error in face recognition: {e}")
            return []
    
    def add_new_face(self, image, name):
        """Add a new face to known faces"""
        try:
            # Convert BGR to RGB
            rgb_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            
            # Detect face locations first
            if not HAS_FACE_RECOGNITION:
                raise ModuleNotFoundError("External package 'face_recognition' not installed. See README for install instructions.")

            face_locations = fr.face_locations(rgb_image)
            
            if len(face_locations) == 0:
                print("❌ No face detected in the image. Please try again.")
                return False
            
            # Get face encodings
            face_encodings = fr.face_encodings(rgb_image, face_locations)
            
            if len(face_encodings) == 0:
                print("❌ Could not extract face features. Please try again.")
                return False
            
            # Save the image
            filename = f"{name}.jpg"
            image_path = os.path.join(self.known_faces_dir, filename)
            cv2.imwrite(image_path, image)
            
            # Add to known faces
            self.known_face_encodings.append(face_encodings[0])
            self.known_face_names.append(name)
            
            print(f"✅ Successfully registered {name}")
            return True
            
        except Exception as e:
            print(f"❌ Error adding new face: {e}")
            return False

    def get_registered_count(self):
        """Get number of registered persons"""
        return len(self.known_face_names)
