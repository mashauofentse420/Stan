from flask import Blueprint, jsonify, request, send_file
import os
import tempfile
import base64
from datetime import datetime
import speech_recognition as sr
from gtts import gTTS
import io

voice_bp = Blueprint('voice', __name__)

@voice_bp.route('/speech-to-text', methods=['POST'])
def speech_to_text():
    """Convert speech audio to text"""
    try:
        # Check if audio data is provided
        if 'audio' not in request.files:
            return jsonify({'error': 'No audio file provided'}), 400
        
        audio_file = request.files['audio']
        
        # Save the uploaded audio to a temporary file
        with tempfile.NamedTemporaryFile(delete=False, suffix='.wav') as temp_audio:
            audio_file.save(temp_audio.name)
            
            # Initialize speech recognition
            recognizer = sr.Recognizer()
            
            # Load and process the audio file
            with sr.AudioFile(temp_audio.name) as source:
                # Adjust for ambient noise
                recognizer.adjust_for_ambient_noise(source)
                # Record the audio
                audio_data = recognizer.record(source)
            
            try:
                # Recognize speech using Google Speech Recognition
                text = recognizer.recognize_google(audio_data)
                
                # Clean up temporary file
                os.unlink(temp_audio.name)
                
                return jsonify({
                    'text': text,
                    'confidence': 1.0,  # Google API doesn't provide confidence scores
                    'timestamp': datetime.utcnow().isoformat()
                })
                
            except sr.UnknownValueError:
                # Clean up temporary file
                os.unlink(temp_audio.name)
                return jsonify({'error': 'Could not understand audio'}), 400
                
            except sr.RequestError as e:
                # Clean up temporary file
                os.unlink(temp_audio.name)
                return jsonify({'error': f'Speech recognition service error: {str(e)}'}), 500
                
    except Exception as e:
        return jsonify({'error': f'Speech-to-text processing failed: {str(e)}'}), 500

@voice_bp.route('/text-to-speech', methods=['POST'])
def text_to_speech():
    """Convert text to speech audio"""
    try:
        data = request.json
        text = data.get('text')
        language = data.get('language', 'en')
        
        if not text:
            return jsonify({'error': 'No text provided'}), 400
        
        # Limit text length to prevent abuse
        if len(text) > 5000:
            return jsonify({'error': 'Text too long (max 5000 characters)'}), 400
        
        # Create TTS object
        tts = gTTS(text=text, lang=language, slow=False)
        
        # Save to a temporary file
        with tempfile.NamedTemporaryFile(delete=False, suffix='.mp3') as temp_audio:
            tts.save(temp_audio.name)
            
            # Read the audio file and encode as base64
            with open(temp_audio.name, 'rb') as audio_file:
                audio_data = audio_file.read()
                audio_base64 = base64.b64encode(audio_data).decode('utf-8')
            
            # Clean up temporary file
            os.unlink(temp_audio.name)
            
            return jsonify({
                'audio_data': audio_base64,
                'format': 'mp3',
                'text': text,
                'language': language,
                'timestamp': datetime.utcnow().isoformat()
            })
            
    except Exception as e:
        return jsonify({'error': f'Text-to-speech processing failed: {str(e)}'}), 500

@voice_bp.route('/voice-chat', methods=['POST'])
def voice_chat():
    """Handle voice chat - combines speech-to-text, AI processing, and text-to-speech"""
    try:
        # Check if audio data is provided
        if 'audio' not in request.files:
            return jsonify({'error': 'No audio file provided'}), 400
        
        user_id = request.form.get('user_id')
        conversation_id = request.form.get('conversation_id')
        language = request.form.get('language', 'en')
        
        if not user_id:
            return jsonify({'error': 'user_id is required'}), 400
        
        audio_file = request.files['audio']
        
        # Step 1: Convert speech to text
        with tempfile.NamedTemporaryFile(delete=False, suffix='.wav') as temp_audio:
            audio_file.save(temp_audio.name)
            
            recognizer = sr.Recognizer()
            
            with sr.AudioFile(temp_audio.name) as source:
                recognizer.adjust_for_ambient_noise(source)
                audio_data = recognizer.record(source)
            
            try:
                user_text = recognizer.recognize_google(audio_data)
            except sr.UnknownValueError:
                os.unlink(temp_audio.name)
                return jsonify({'error': 'Could not understand audio'}), 400
            except sr.RequestError as e:
                os.unlink(temp_audio.name)
                return jsonify({'error': f'Speech recognition service error: {str(e)}'}), 500
            
            # Clean up audio file
            os.unlink(temp_audio.name)
        
        # Step 2: Process with AI (import here to avoid circular imports)
        from src.routes.ai_assistant import chat
        from flask import current_app
        
        with current_app.test_request_context(
            '/api/chat',
            method='POST',
            json={
                'user_id': int(user_id),
                'conversation_id': int(conversation_id) if conversation_id else None,
                'message': user_text,
                'message_type': 'voice'
            }
        ):
            ai_response = chat()
            
            if ai_response.status_code != 200:
                return ai_response
            
            ai_data = ai_response.get_json()
            ai_text = ai_data['ai_response']['content']
        
        # Step 3: Convert AI response to speech
        tts = gTTS(text=ai_text, lang=language, slow=False)
        
        with tempfile.NamedTemporaryFile(delete=False, suffix='.mp3') as temp_response_audio:
            tts.save(temp_response_audio.name)
            
            with open(temp_response_audio.name, 'rb') as audio_file:
                response_audio_data = audio_file.read()
                response_audio_base64 = base64.b64encode(response_audio_data).decode('utf-8')
            
            os.unlink(temp_response_audio.name)
        
        return jsonify({
            'conversation_id': ai_data['conversation_id'],
            'user_text': user_text,
            'ai_text': ai_text,
            'ai_audio': response_audio_base64,
            'audio_format': 'mp3',
            'language': language,
            'timestamp': datetime.utcnow().isoformat()
        })
        
    except Exception as e:
        return jsonify({'error': f'Voice chat processing failed: {str(e)}'}), 500

@voice_bp.route('/supported-languages', methods=['GET'])
def get_supported_languages():
    """Get list of supported languages for TTS"""
    languages = {
        'en': 'English',
        'es': 'Spanish',
        'fr': 'French',
        'de': 'German',
        'it': 'Italian',
        'pt': 'Portuguese',
        'ru': 'Russian',
        'ja': 'Japanese',
        'ko': 'Korean',
        'zh': 'Chinese (Mandarin)'
    }
    
    return jsonify({
        'languages': languages,
        'default': 'en'
    })

