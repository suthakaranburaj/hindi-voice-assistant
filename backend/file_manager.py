import os
import shutil

class FileManager:
    def __init__(self):
        # Define common paths
        self.home = os.path.expanduser("~")
        self.desktop = os.path.join(self.home, "Desktop")
        self.documents = os.path.join(self.home, "Documents")
        
        print(f"Home directory: {self.home}")  # Debug print
        print(f"Desktop path: {self.desktop}")  # Debug print
        print(f"Documents path: {self.documents}")  # Debug print
        
        # Create directories if they don't exist
        os.makedirs(self.desktop, exist_ok=True)
        os.makedirs(self.documents, exist_ok=True)

    def get_location_path(self, location):
        """Get full path for location"""
        location_map = {
            'desktop': self.desktop,
            'documents': self.documents,
            'current': os.getcwd()
        }
        path = location_map.get(location, self.desktop)
        print(f"Location: {location}, Path: {path}")  # Debug print
        return path

    def execute_command(self, command_data):
        """Execute file operation commands"""
        command_type = command_data['command_type']
        parameters = command_data['parameters']
        location = parameters['location']
        name = parameters['name']
        
        print(f"Executing command: {command_type}")  # Debug print
        print(f"Parameters: {parameters}")  # Debug print
        
        location_path = self.get_location_path(location)
        
        try:
            if command_type == 'create_file':
                return self.create_file(location_path, name)
            elif command_type == 'create_folder':
                return self.create_folder(location_path, name)
            elif command_type == 'delete_file':
                return self.delete_file(location_path, name)
            elif command_type == 'delete_folder':
                return self.delete_folder(location_path, name)
            else:
                return {"success": False, "message": "Unknown command"}
                
        except Exception as e:
            print(f"Error executing command: {e}")  # Debug print
            return {"success": False, "message": f"Error: {str(e)}"}

    def create_file(self, location, name):
        """Create a new file"""
        print(f"Creating file. Location: {location}, Name: {name}")  # Debug print
        
        if not name:
            name = "नई_फाइल.txt"
        elif not name.endswith(('.txt', '.doc', '.pdf')):
            name += ".txt"
            
        file_path = os.path.join(location, name)
        print(f"Final file path: {file_path}")  # Debug print
        
        try:
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write("यह फाइल आपके आदेश से बनाई गई है।")
            
            # Verify file was created
            if os.path.exists(file_path):
                print(f"File successfully created: {file_path}")  # Debug print
                return {
                    "success": True, 
                    "message": f"फाइल '{name}' सफलतापूर्वक बनाई गई",
                    "path": file_path
                }
            else:
                print(f"File creation failed - file doesn't exist: {file_path}")  # Debug print
                return {"success": False, "message": f"फाइल बनाने में असफल: {file_path}"}
                
        except Exception as e:
            print(f"Error creating file: {e}")  # Debug print
            return {"success": False, "message": f"फाइल बनाने में त्रुटि: {str(e)}"}

    def create_folder(self, location, name):
        """Create a new folder"""
        print(f"Creating folder. Location: {location}, Name: {name}")  # Debug print
        
        if not name:
            name = "नया_फोल्डर"
            
        folder_path = os.path.join(location, name)
        print(f"Final folder path: {folder_path}")  # Debug print
        
        try:
            os.makedirs(folder_path, exist_ok=True)
            
            # Verify folder was created
            if os.path.exists(folder_path):
                print(f"Folder successfully created: {folder_path}")  # Debug print
                return {
                    "success": True, 
                    "message": f"फोल्डर '{name}' सफलतापूर्वक बनाया गया",
                    "path": folder_path
                }
            else:
                print(f"Folder creation failed - folder doesn't exist: {folder_path}")  # Debug print
                return {"success": False, "message": f"फोल्डर बनाने में असफल: {folder_path}"}
                
        except Exception as e:
            print(f"Error creating folder: {e}")  # Debug print
            return {"success": False, "message": f"फोल्डर बनाने में त्रुटि: {str(e)}"}

    # ... rest of the methods remain the same ...
    def delete_file(self, location, name):
        """Delete a file"""
        if not name:
            return {"success": False, "message": "फाइल का नाम निर्दिष्ट करें"}
            
        file_path = os.path.join(location, name)
        
        try:
            if os.path.isfile(file_path):
                os.remove(file_path)
                return {
                    "success": True, 
                    "message": f"फाइल '{name}' सफलतापूर्वक डिलीट की गई"
                }
            else:
                return {"success": False, "message": f"फाइल '{name}' नहीं मिली"}
        except Exception as e:
            return {"success": False, "message": f"फाइल डिलीट करने में त्रुटि: {str(e)}"}

    def delete_folder(self, location, name):
        """Delete a folder"""
        if not name:
            return {"success": False, "message": "फोल्डर का नाम निर्दिष्ट करें"}
            
        folder_path = os.path.join(location, name)
        
        try:
            if os.path.isdir(folder_path):
                shutil.rmtree(folder_path)
                return {
                    "success": True, 
                    "message": f"फोल्डर '{name}' सफलतापूर्वक डिलीट किया गया"
                }
            else:
                return {"success": False, "message": f"फोल्डर '{name}' नहीं मिला"}
        except Exception as e:
            return {"success": False, "message": f"फोल्डर डिलीट करने में त्रुटि: {str(e)}"}