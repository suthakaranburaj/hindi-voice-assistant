import speech_recognition as sr
import io
from googletrans import Translator
import re

class NLPProcessor:
    def __init__(self):
        self.recognizer = sr.Recognizer()
        self.translator = Translator()
        
        # Improved Hindi command patterns with better NLP matching
        self.command_patterns = {
            'create_file': [
                r'फाइल\s+बनाओ',
                r'नई\s+फाइल\s+बनाओ',
                r'फाइल\s+बनाइए',
                r'फाइल\s+बना\s+दो',
                r'फाइल\s+क्रिएट\s+करो',
                r'फाइल\s+बनाइये'
            ],
            'create_folder': [
                r'फोल्डर\s+बनाओ',
                r'नया\s+फोल्डर\s+बनाओ',
                r'डायरेक्टरी\s+बनाओ',
                r'फोल्डर\s+बनाइए',
                r'फोल्डर\s+बना\s+दो',
                r'नया\s+फोल्डर\s+बनाइये'
            ],
            'delete_file': [
                r'फाइल\s+डिलीट\s+करो',
                r'फाइल\s+हटाओ',
                r'फाइल\s+मिटाओ',
                r'फाइल\s+डिलीट\s+कर\s+दो',
                r'फाइल\s+डिलीट\s+करिए'
            ],
            'delete_folder': [
                r'फोल्डर\s+डिलीट\s+करो',
                r'फोल्डर\s+हटाओ',
                r'फोल्डर\s+मिटाओ',
                r'फोल्डर\s+डिलीट\s+कर\s+दो'
            ]
        }
        
        # Location patterns
        self.location_patterns = {
            'desktop': [r'डेस्कटॉप', r'डेस्कटॉप\s+पर', r'डेस्कटॉप\s+में'],
            'documents': [r'डॉक्यूमेंट्स', r'डॉक्यूमेंट्स\s+में', r'दस्तावेज़'],
            'current': [r'यहाँ', r'इस\s+जगह', r'मौजूदा\s+जगह', r'करंट\s+डायरेक्टरी']
        }

    def speech_to_text(self, audio_bytes):
        """Convert speech audio to Hindi text using Google Speech Recognition"""
        try:
            # Create audio file from bytes
            audio_file = sr.AudioFile(io.BytesIO(audio_bytes))
            
            with audio_file as source:
                # Adjust for ambient noise and record
                self.recognizer.adjust_for_ambient_noise(source)
                audio_data = self.recognizer.record(source)
                
            # Recognize speech using Google Speech Recognition
            text = self.recognizer.recognize_google(audio_data, language='hi-IN')
            print(f"Recognized Hindi text: {text}")  # Debug print
            return text
            
        except sr.UnknownValueError:
            print("Google Speech Recognition could not understand audio")
            return None
        except sr.RequestError as e:
            print(f"Could not request results from Google Speech Recognition service; {e}")
            return None
        except Exception as e:
            print(f"Error in speech recognition: {e}")
            return None

    def extract_parameters(self, text):
        """Extract parameters like filename, folder name, and location using improved NLP patterns"""
        parameters = {
            'name': None,
            'location': 'desktop'  # Default location
        }
        
        print(f"Extracting parameters from: {text}")  # Debug print
        
        # IMPROVED: Better filename extraction for Hindi multi-word names
        name_patterns = [
            r'नाम\s+([\w\s\u0900-\u097F]+?)\s+(?:हो|बनाओ|रखो|दो|करो|$)',  # Improved for Hindi characters
            r'नाम\s+([\w\s\u0900-\u097F]+)',  # Simple name pattern
            r'(\w+[\w\s\u0900-\u097F]*?)\s+(?:नाम|फाइल|फोल्डर)',  # Name before file/folder
            r'बनाओ\s+([\w\s\u0900-\u097F]+?)\s+(?:नाम|फाइल|फोल्डर)',  # Create pattern
            r'क्रिएट\s+([\w\s\u0900-\u097F]+?)\s+(?:फाइल|फोल्डर)'  # English mixed pattern
        ]
        
        for pattern in name_patterns:
            match = re.search(pattern, text, re.IGNORECASE | re.UNICODE)
            if match:
                extracted_name = match.group(1).strip()
                # Clean up the extracted name - remove common command words
                cleaned_name = self.clean_extracted_name(extracted_name)
                if cleaned_name:
                    parameters['name'] = cleaned_name
                    print(f"Found name with pattern '{pattern}': {parameters['name']}")  # Debug print
                    break
        
        # IMPROVED: If no name found with patterns, try context-based extraction
        if not parameters['name']:
            parameters['name'] = self.extract_name_from_context(text)
            if parameters['name']:
                print(f"Found name from context extraction: {parameters['name']}")
        
        # If still no name, use default
        if not parameters['name']:
            parameters['name'] = "नई_फाइल"
            print("Using default name: नई_फाइल")  # Debug print
        
        # Extract location
        for location, patterns in self.location_patterns.items():
            for pattern in patterns:
                if re.search(pattern, text, re.IGNORECASE):
                    parameters['location'] = location
                    print(f"Found location: {location}")  # Debug print
                    break
        
        print(f"Final parameters: {parameters}")  # Debug print
        return parameters

    def clean_extracted_name(self, name):
        """Clean the extracted name by removing common command words"""
        # Common Hindi command words to remove
        command_words = ['फाइल', 'फोल्डर', 'बनाओ', 'डिलीट', 'हटाओ', 'मिटाओ', 
                        'नाम', 'करो', 'बना', 'दो', 'नई', 'नया', 'क्रिएट', 
                        'डिलीट', 'पर', 'में', 'एक', 'जिसका', 'जिसका नाम']
        
        words = name.split()
        cleaned_words = [word for word in words if word.lower() not in command_words]
        
        return ' '.join(cleaned_words).strip() if cleaned_words else None

    def extract_name_from_context(self, text):
        """Extract filename from context when direct patterns don't work"""
        # Look for patterns like "रिपोर्ट नाम की फाइल" or "रिपोर्ट फाइल बनाओ"
        context_patterns = [
            r'([\w\s\u0900-\u097F]+?)\s+(?:नाम\s+की\s+फाइल|नाम\s+की\s+फोल्डर)',
            r'([\w\s\u0900-\u097F]+?)\s+(?:फाइल\s+बनाओ|फोल्डर\s+बनाओ)',
            r'([\w\s\u0900-\u097F]+?)\s+(?:बनाओ|क्रिएट)'
        ]
        
        for pattern in context_patterns:
            match = re.search(pattern, text, re.IGNORECASE | re.UNICODE)
            if match:
                extracted = match.group(1).strip()
                cleaned = self.clean_extracted_name(extracted)
                if cleaned:
                    return cleaned
        
        return None

    def process_hindi_command(self, hindi_text):
        """Process Hindi text command using improved NLP pattern matching"""
        if not hindi_text:
            return {'valid': False, 'error': 'No text provided'}
        
        hindi_text = hindi_text.lower()
        print(f"Processing Hindi command: {hindi_text}")  # Debug print
        
        # Check for command patterns using NLP-based matching
        for command_type, patterns in self.command_patterns.items():
            for pattern in patterns:
                if re.search(pattern, hindi_text, re.IGNORECASE):
                    parameters = self.extract_parameters(hindi_text)
                    
                    result = {
                        'valid': True,
                        'command_type': command_type,
                        'parameters': parameters,
                        'original_text': hindi_text
                    }
                    print(f"Command recognized: {result}")  # Debug print
                    return result
        
        print("No valid command found")  # Debug print
        return {'valid': False, 'error': 'No valid command found'}

    def translate_to_english(self, hindi_text):
        """Optional: Translate Hindi to English for better processing"""
        try:
            translation = self.translator.translate(hindi_text, src='hi', dest='en')
            return translation.text
        except:
            return hindi_text