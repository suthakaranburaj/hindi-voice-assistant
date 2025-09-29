from flask import Flask, request, jsonify
from flask_cors import CORS
import os
import base64
from nlp_processor import NLPProcessor
from file_manager import FileManager

app = Flask(__name__)
CORS(app)

nlp_processor = NLPProcessor()
file_manager = FileManager()

@app.route('/')
def home():
    return jsonify({"message": "Hindi Voice Assistant API is running"})

@app.route('/process-voice', methods=['POST'])
def process_voice():
    try:
        data = request.json
        audio_data = data.get('audio')
        
        if not audio_data:
            return jsonify({"error": "No audio data received"}), 400
        
        # Decode base64 audio data
        audio_bytes = base64.b64decode(audio_data.split(',')[1])
        
        # Process audio and convert to text
        hindi_text = nlp_processor.speech_to_text(audio_bytes)
        
        if not hindi_text:
            return jsonify({"error": "Could not understand audio"}), 400
        
        # Process the Hindi command
        command_result = nlp_processor.process_hindi_command(hindi_text)
        
        # Execute the command
        if command_result['valid']:
            execution_result = file_manager.execute_command(command_result)
            return jsonify({
                "original_text": hindi_text,
                "command_type": command_result['command_type'],
                "parameters": command_result['parameters'],
                "result": execution_result,
                "success": True
            })
        else:
            return jsonify({
                "original_text": hindi_text,
                "error": "Could not understand the command",
                "success": False
            })
            
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/test-command', methods=['POST'])
def test_command():
    """Endpoint for testing text commands directly"""
    data = request.json
    hindi_text = data.get('text', '')
    
    command_result = nlp_processor.process_hindi_command(hindi_text)
    
    if command_result['valid']:
        execution_result = file_manager.execute_command(command_result)
        return jsonify({
            "original_text": hindi_text,
            "command_type": command_result['command_type'],
            "parameters": command_result['parameters'],
            "result": execution_result,
            "success": True
        })
    else:
        return jsonify({
            "original_text": hindi_text,
            "error": "Could not understand the command",
            "success": False
        })

if __name__ == '__main__':
    app.run(debug=True, port=5000)