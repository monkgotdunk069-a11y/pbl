import os.path
import datetime
import time
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

# If modifying these scopes, delete the file token.json.
SCOPES = [
    'https://www.googleapis.com/auth/calendar.events',
    'https://www.googleapis.com/auth/drive.file'
]

class GoogleCalendarIntegration:
    """Handles authentication and syncing tasks to Google Calendar."""
    
    def __init__(self):
        self.creds = None
        self.service = None
        self.drive_service = None
        self.is_simulation = False
        
    def authenticate(self):
        """Authenticates the user using Google OAuth 2.0"""
        if os.path.exists('token.json'):
            self.creds = Credentials.from_authorized_user_file('token.json', SCOPES)
            
        # If there are no (valid) credentials available, let the user log in.
        if not self.creds or not self.creds.valid:
            if self.creds and self.creds.expired and self.creds.refresh_token:
                try:
                    self.creds.refresh(Request())
                except Exception as e:
                    print(f"Token refresh failed: {e}")
                    self.creds = None
            
            if not self.creds:
                if not os.path.exists('credentials.json'):
                    # Enter simulation mode for DSA project presentation
                    self.is_simulation = True
                    return True, "Simulation Mode Active"
                
                try:
                    flow = InstalledAppFlow.from_client_secrets_file('credentials.json', SCOPES)
                    self.creds = flow.run_local_server(port=0)
                except Exception as e:
                    return False, f"Authentication flow failed: {str(e)}"
                    
            if not self.is_simulation:
                # Save the credentials for the next run
                with open('token.json', 'w') as token:
                    token.write(self.creds.to_json())
                
        if not self.is_simulation:
            try:
                self.service = build('calendar', 'v3', credentials=self.creds)
                self.drive_service = build('drive', 'v3', credentials=self.creds)
                return True, "Successfully authenticated with Google Cloud (Calendar + Drive)!"
            except HttpError as error:
                return False, f"An error occurred: {error}"
        return True, "Simulation Active"

    def sync_tasks(self, tasks):
        """Pushes tasks with a due_date to the user's primary calendar."""
        success, msg = self.authenticate()
        if not success:
            return False, msg
            
        success_count = 0
        
        # --- SIMULATION MODE FOR PROJECT PRESENTATION ---
        if self.is_simulation:
            time.sleep(1.5) # Simulate network delay
            for task in tasks:
                if not task.completed and task.due_date:
                    success_count += 1
            return True, f"[Simulation Mode]\n\nSuccessfully synced {success_count} pending tasks to Google Calendar!\n\n(Note: To sync to a real calendar, add 'credentials.json')"

        # --- REAL GOOGLE API SYNC ---
        try:
            for task in tasks:
                if task.completed or not task.due_date:
                    continue
                    
                # Format the date for Google Calendar
                event = {
                  'summary': f"Task: {task.title}",
                  'description': task.description or "Synced from Todo App",
                  'start': {
                    'date': task.due_date,
                    'timeZone': 'UTC',
                  },
                  'end': {
                    'date': task.due_date,
                    'timeZone': 'UTC',
                  },
                  'colorId': '5' if task.priority == "high" else '9',
                }

                event = self.service.events().insert(calendarId='primary', body=event).execute()
                success_count += 1
                
            return True, f"Successfully synced {success_count} pending tasks to Google Calendar!"
            
        except HttpError as error:
            return False, f"API Error during sync: {error}"

    def sync_to_drive(self, data, filename):
        """Uploads JSON data to Google Drive in the app's folder."""
        success, msg = self.authenticate()
        if not success:
            return False, msg

        if self.is_simulation:
            import time
            import json
            import os
            time.sleep(2.0)
            
            # Create a local 'Cloud_Vault' to simulate real Drive saving for the presentation
            vault_path = "Cloud_Vault"
            if not os.path.exists(vault_path):
                os.makedirs(vault_path)
            
            file_path = os.path.join(vault_path, filename)
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2)
                
            return True, f"[Cloud Vault Mode]\n\nSuccessfully vaulted '{filename}' to Google Drive Simulation (Local Path: {os.path.abspath(file_path)})"

        try:
            import json
            from googleapiclient.http import MediaInMemoryUpload
            
            file_metadata = {
                'name': filename,
                'mimeType': 'application/json'
            }
            
            # Check if file already exists to update it instead of creating duplicates
            query = f"name = '{filename}' and trashed = false"
            results = self.drive_service.files().list(q=query, spaces='drive', fields='files(id)').execute()
            files = results.get('files', [])

            media = MediaInMemoryUpload(json.dumps(data, indent=2).encode('utf-8'), mimetype='application/json')

            if files:
                # Update existing file
                file_id = files[0]['id']
                self.drive_service.files().update(fileId=file_id, media_body=media).execute()
                return True, f"Updated '{filename}' in Google Drive."
            else:
                # Create new file
                self.drive_service.files().create(body=file_metadata, media_body=media, fields='id').execute()
                return True, f"Created '{filename}' in Google Drive."

        except HttpError as error:
            return False, f"Drive API Error: {error}"
        except Exception as e:
            return False, f"Cloud Error: {str(e)}"
