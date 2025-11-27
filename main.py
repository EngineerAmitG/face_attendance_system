import cv2
import time
import os
import sys
from face_recognizer import FaceRecognizer, HAS_FACE_RECOGNITION
from database import AttendanceDB
from utils import draw_face_boxes, capture_face_for_registration, get_valid_name

class FaceAttendanceSystem:
    def __init__(self):
        print("Initializing Face Recognition System...")
        if not HAS_FACE_RECOGNITION:
            print("⚠️  Warning: Optional dependency 'face_recognition' is not installed.")
            print("   -> Without it, face detection/recognition will not work.")
            print("   -> To install: follow README instructions (conda recommended on Windows)")
        self.face_recognizer = FaceRecognizer()
        self.attendance_db = AttendanceDB()
        
        # Initialize camera
        self.camera = cv2.VideoCapture(0)
        if not self.camera.isOpened():
            print("❌ Warning: Cannot access camera. Some features may not work.")
        
        self.last_attendance_mark = {}
        self.cooldown_period = 30  # seconds
        
    def show_main_menu(self):
        """Display main menu"""
        while True:
            print("\n" + "="*50)
            print("        FACE RECOGNITION ATTENDANCE SYSTEM")
            print("="*50)
            print(f"Registered Persons: {self.face_recognizer.get_registered_count()}")
            print("="*50)
            print("1. Register New Person")
            print("2. Take Attendance")
            print("3. View Today's Attendance")
            print("4. Generate Report")
            print("5. List Registered Persons")
            print("6. Exit")
            print("="*50)
            
            choice = input("Choose an option (1-6): ").strip()
            
            if choice == '1':
                self.register_new_person()
            elif choice == '2':
                self.take_attendance()
            elif choice == '3':
                self.view_todays_attendance()
            elif choice == '4':
                self.generate_report()
            elif choice == '5':
                self.list_registered_persons()
            elif choice == '6':
                print("Thank you for using the system!")
                if self.camera.isOpened():
                    self.camera.release()
                cv2.destroyAllWindows()
                break
            else:
                print("Invalid choice! Please try again.")
    
    def register_new_person(self):
        """Register a new person - STEP 1"""
        print("\n" + "="*30)
        print("    REGISTER NEW PERSON")
        print("="*30)
        
        # Check if camera is available
        if not self.camera.isOpened():
            print("❌ Camera not available. Please check your camera connection.")
            return
        
        # Check if person already exists
        name = get_valid_name()
        if self.face_recognizer.is_person_registered(name):
            print(f"❌ Person '{name}' is already registered!")
            return
        
        print(f"\nRegistering: {name}")
        print("Please look directly at the camera...")
        
        # Capture face image
        frame = capture_face_for_registration()
        if frame is None:
            print("❌ Face registration cancelled.")
            return
        
        # Add to known faces
        if self.face_recognizer.add_new_face(frame, name):
            print(f"✅ Successfully registered {name}")
            print("They can now use the attendance system!")
        else:
            print("❌ Failed to register face. Please try again.")
    
    def take_attendance(self):
        """Take attendance - STEP 2"""
        print("\n" + "="*30)
        print("      TAKE ATTENDANCE")
        print("="*30)
        
        # Check if camera is available
        if not self.camera.isOpened():
            print("❌ Camera not available. Please check your camera connection.")
            return
        
        # Check if any faces are registered
        if self.face_recognizer.get_registered_count() == 0:
            print("❌ No registered persons found!")
            print("Please register persons first using Option 1.")
            return
        
        print(f"✅ {self.face_recognizer.get_registered_count()} persons registered")
        print("Starting camera for attendance...")
        print("Press 'q' to return to menu")
        
        self._run_attendance_loop()
    
    def _run_attendance_loop(self):
        """Main attendance loop"""
        while True:
            ret, frame = self.camera.read()
            if not ret:
                print("❌ Failed to grab frame")
                break
            
            # Recognize faces
            recognized_faces = self.face_recognizer.recognize_faces(frame)
            
            # Mark attendance for recognized faces
            for face in recognized_faces:
                name = face['name']
                if name != "Unknown":
                    self._mark_attendance_if_eligible(name)
            
            # Draw face boxes and labels
            frame = draw_face_boxes(frame, recognized_faces)
            
            # Display recognized names on screen
            self._display_attendance_status(frame, recognized_faces)
            
            # Display frame
            cv2.imshow('Take Attendance - Press Q to quit', frame)
            
            # Handle key press
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
        
        cv2.destroyAllWindows()
    
    def _mark_attendance_if_eligible(self, name):
        """Mark attendance with cooldown period"""
        current_time = time.time()
        
        # Check if enough time has passed since last mark
        if name in self.last_attendance_mark:
            time_since_last_mark = current_time - self.last_attendance_mark[name]
            if time_since_last_mark < self.cooldown_period:
                return
        
        # Mark attendance
        if self.attendance_db.mark_attendance(name):
            print(f"✅ Attendance marked for: {name}")
            self.last_attendance_mark[name] = current_time
        else:
            print(f"ℹ️  Attendance already marked today for: {name}")
    
    def _display_attendance_status(self, frame, recognized_faces):
        """Display attendance status on the video frame"""
        recognized_names = [face['name'] for face in recognized_faces if face['name'] != 'Unknown']
        if recognized_names:
            status_text = "Recognized: " + ", ".join(recognized_names)
        else:
            status_text = "No recognized faces"
            
        cv2.putText(frame, status_text, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        
        # Display instructions
        cv2.putText(frame, "Press 'Q' to quit", (10, frame.shape[0] - 10), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
    
    def view_todays_attendance(self):
        """View today's attendance records"""
        print("\n" + "="*30)
        print("    TODAY'S ATTENDANCE")
        print("="*30)
        
        today_attendance = self.attendance_db.get_today_attendance()
        
        if today_attendance.empty:
            print("No attendance records for today.")
        else:
            print(today_attendance.to_string(index=False))
            print(f"\nTotal Present: {len(today_attendance)}")
        
        input("\nPress Enter to continue...")
    
    def generate_report(self):
        """Generate attendance report"""
        print("\n" + "="*30)
        print("    GENERATE ATTENDANCE REPORT")
        print("="*30)
        
        start_date = input("Enter start date (YYYY-MM-DD): ").strip()
        end_date = input("Enter end date (YYYY-MM-DD): ").strip()
        
        if not start_date or not end_date:
            print("❌ Please enter both start and end dates.")
            return
        
        report = self.attendance_db.get_attendance_report(start_date, end_date)
        
        if report.empty:
            print("No records found for the specified period.")
        else:
            print(f"\n=== Attendance Report ({start_date} to {end_date}) ===")
            print(report.to_string(index=False))
            
            # Save to file
            filename = f"attendance_report_{start_date}_to_{end_date}.csv"
            report.to_csv(f"attendance/{filename}", index=False)
            print(f"\n✅ Report saved as: {filename}")
        
        input("\nPress Enter to continue...")
    
    def list_registered_persons(self):
        """List all registered persons"""
        print("\n" + "="*30)
        print("    REGISTERED PERSONS")
        print("="*30)
        
        if self.face_recognizer.get_registered_count() == 0:
            print("No persons registered yet.")
        else:
            print(f"Total Registered: {self.face_recognizer.get_registered_count()}")
            print("\nRegistered Persons:")
            for i, name in enumerate(self.face_recognizer.known_face_names, 1):
                print(f"{i}. {name}")
        
        input("\nPress Enter to continue...")

if __name__ == "__main__":
    try:
        system = FaceAttendanceSystem()
        system.show_main_menu()
    except KeyboardInterrupt:
        print("\n\nProgram interrupted by user. Exiting...")
    except Exception as e:
        print(f"\n❌ An error occurred: {e}")
        print("Please make sure all dependencies are installed correctly.")
    finally:
        cv2.destroyAllWindows()