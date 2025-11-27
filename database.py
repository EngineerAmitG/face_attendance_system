import csv
import os
from datetime import datetime
import pandas as pd

class AttendanceDB:
    def __init__(self, csv_file='attendance/attendance_records.csv'):
        self.csv_file = csv_file
        self._ensure_directory()
        self._create_csv_if_not_exists()
    
    def _ensure_directory(self):
        os.makedirs(os.path.dirname(self.csv_file), exist_ok=True)
    
    def _create_csv_if_not_exists(self):
        if not os.path.exists(self.csv_file):
            with open(self.csv_file, 'w', newline='') as file:
                writer = csv.writer(file)
                writer.writerow(['Name', 'Date', 'Time', 'Status'])
    
    def mark_attendance(self, name, status='Present'):
        current_time = datetime.now()
        date = current_time.strftime('%Y-%m-%d')
        time = current_time.strftime('%H:%M:%S')
        
        # Check if already marked today
        if self.is_already_marked(name, date):
            return False
        
        with open(self.csv_file, 'a', newline='') as file:
            writer = csv.writer(file)
            writer.writerow([name, date, time, status])
        
        return True
    
    def is_already_marked(self, name, date):
        try:
            df = pd.read_csv(self.csv_file)
            if not df.empty:
                return ((df['Name'] == name) & (df['Date'] == date)).any()
        except (pd.errors.EmptyDataError, FileNotFoundError):
            pass
        return False
    
    def get_today_attendance(self):
        today = datetime.now().strftime('%Y-%m-%d')
        try:
            df = pd.read_csv(self.csv_file)
            return df[df['Date'] == today]
        except (pd.errors.EmptyDataError, FileNotFoundError):
            return pd.DataFrame()
    
    def get_attendance_report(self, start_date=None, end_date=None):
        try:
            df = pd.read_csv(self.csv_file)
            if start_date and end_date:
                mask = (df['Date'] >= start_date) & (df['Date'] <= end_date)
                return df[mask]
            return df
        except (pd.errors.EmptyDataError, FileNotFoundError):
            return pd.DataFrame()