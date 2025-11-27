import cv2
import numpy as np
import re

def draw_face_boxes(frame, recognized_faces):
    """Draw bounding boxes and labels on the frame"""
    for face in recognized_faces:
        top, right, bottom, left = face['location']
        name = face['name']
        confidence = face.get('confidence', 0)
        
        # Choose color based on recognition status
        if name == "Unknown":
            color = (0, 0, 255)  # Red for unknown
        else:
            color = (0, 255, 0)  # Green for recognized
        
        # Draw rectangle
        cv2.rectangle(frame, (left, top), (right, bottom), color, 2)
        
        # Draw label background
        label_height = 35
        cv2.rectangle(frame, (left, bottom - label_height), (right, bottom), color, cv2.FILLED)
        
        # Draw name
        font = cv2.FONT_HERSHEY_DUPLEX
        cv2.putText(frame, name, (left + 6, bottom - 6), font, 0.6, (255, 255, 255), 1)
        
        # Draw confidence if available and recognized
        if name != "Unknown":
            confidence_text = f"{confidence:.2f}"
            cv2.putText(frame, confidence_text, (left + 6, top - 6), font, 0.5, color, 1)
    
    return frame

def capture_face_for_registration():
    """Capture face image for new registration"""
    cap = cv2.VideoCapture(0)
    
    if not cap.isOpened():
        print("❌ Cannot access camera")
        return None
    
    print("📷 Camera activated...")
    print("💡 Instructions:")
    print("   - Look directly at the camera")
    print("   - Ensure good lighting")
    print("   - Keep a neutral expression")
    print("   - Press SPACE to capture")
    print("   - Press ESC to cancel")
    
    captured_frame = None
    
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        
        # Display instructions on frame
        instructions = [
            "Face Registration",
            "Look at camera",
            "Press SPACE to capture",
            "Press ESC to cancel"
        ]
        
        for i, text in enumerate(instructions):
            y_position = 30 + i * 30
            cv2.putText(frame, text, (10, y_position), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        
        cv2.imshow('Register Face - Press SPACE to capture', frame)
        
        key = cv2.waitKey(1) & 0xFF
        if key == 32:  # SPACE
            captured_frame = frame.copy()
            print("✅ Face captured!")
            break
        elif key == 27:  # ESC
            print("❌ Registration cancelled")
            break
    
    cap.release()
    cv2.destroyAllWindows()
    return captured_frame

def get_valid_name():
    """Get a valid name from user input"""
    while True:
        name = input("Enter person's name: ").strip()
        
        if not name:
            print("❌ Name cannot be empty. Please try again.")
            continue
        
        # Remove any file extension if accidentally added
        name = name.split('.')[0]
        
        # Check for invalid characters
        if not re.match(r'^[a-zA-Z0-9_\- ]+$', name):
            print("❌ Name can only contain letters, numbers, spaces, hyphens, and underscores.")
            continue
        
        return name