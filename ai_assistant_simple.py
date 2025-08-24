from flask import Blueprint, jsonify, request, current_app
from src.models.conversation import Conversation, Message, db
from src.models.user import User
from datetime import datetime
import os

ai_assistant_bp = Blueprint('ai_assistant', __name__)

def detect_intent(message):
    """Detect user intent to determine if special capabilities are needed"""
    message_lower = message.lower()
    
    # Code-related intents
    if any(keyword in message_lower for keyword in ['code', 'program', 'function', 'debug', 'error', 'python', 'javascript', 'java']):
        return 'code'
    
    # Search-related intents
    if any(keyword in message_lower for keyword in ['search', 'find', 'look up', 'what is', 'tell me about', 'information about']):
        return 'search'
    
    # News-related intents
    if any(keyword in message_lower for keyword in ['news', 'latest', 'recent', 'current events', 'breaking']):
        return 'news'
    
    return 'general'

@ai_assistant_bp.route('/chat', methods=['POST'])
def chat():
    try:
        data = request.json
        user_id = data.get('user_id')
        conversation_id = data.get('conversation_id')
        message = data.get('message')
        message_type = data.get('message_type', 'text')
        
        if not user_id or not message:
            return jsonify({'error': 'user_id and message are required'}), 400
        
        # Get or create conversation
        if conversation_id:
            conversation = Conversation.query.get(conversation_id)
            if not conversation:
                return jsonify({'error': 'Conversation not found'}), 404
        else:
            conversation = Conversation(
                user_id=user_id,
                title=message[:50] + "..." if len(message) > 50 else message,
                created_at=datetime.utcnow()
            )
            db.session.add(conversation)
            db.session.commit()
        
        # Save user message
        user_message = Message(
            conversation_id=conversation.id,
            role='user',
            content=message,
            message_type=message_type,
            timestamp=datetime.utcnow()
        )
        db.session.add(user_message)
        
        # Detect intent and prepare context
        intent = detect_intent(message)
        
        # Generate mock AI response for deployment testing
        if intent == 'code':
            ai_response_content = f"I'd be happy to help you with coding! You asked: '{message}'. In a full deployment, I would provide detailed code examples and explanations here."
        elif intent == 'search':
            ai_response_content = f"I can help you search for information about '{message}'. In a full deployment, I would search the web and provide current information."
        elif intent == 'news':
            ai_response_content = f"You're looking for news about '{message}'. In a full deployment, I would fetch the latest news articles and updates."
        else:
            ai_response_content = f"Hello! I'm Stan, your personal AI assistant. You said: '{message}'. I'm currently running in demo mode for deployment testing. In the full version, I would provide comprehensive assistance with coding, search, and general questions."
        
        # Save AI response
        ai_message = Message(
            conversation_id=conversation.id,
            role='assistant',
            content=ai_response_content,
            message_type='text',
            timestamp=datetime.utcnow()
        )
        db.session.add(ai_message)
        db.session.commit()
        
        return jsonify({
            'conversation_id': conversation.id,
            'ai_response': {
                'content': ai_response_content,
                'timestamp': ai_message.timestamp.isoformat(),
                'intent_detected': intent
            },
            'user_message': {
                'content': message,
                'timestamp': user_message.timestamp.isoformat(),
                'type': message_type
            }
        })
        
    except Exception as e:
        return jsonify({'error': f'Chat processing failed: {str(e)}'}), 500

@ai_assistant_bp.route('/capabilities', methods=['GET'])
def get_capabilities():
    """Get list of Stan's capabilities"""
    capabilities = {
        'general': {
            'name': 'General Assistance',
            'description': 'Answer questions, have conversations, provide explanations',
            'features': ['Q&A', 'Conversations', 'Explanations', 'Advice']
        },
        'coding': {
            'name': 'Coding Assistant',
            'description': 'Help with programming tasks, debugging, and code review',
            'features': ['Code Generation', 'Debugging', 'Code Review', 'Optimization', 'Explanation']
        },
        'search': {
            'name': 'Information Search',
            'description': 'Search for information, news, and research',
            'features': ['Web Search', 'News Search', 'Academic Search', 'Image Search']
        },
        'voice': {
            'name': 'Voice Communication',
            'description': 'Communicate through speech and voice',
            'features': ['Speech-to-Text', 'Text-to-Speech', 'Voice Chat', 'Multi-language Support']
        },
        'productivity': {
            'name': 'Productivity Tools',
            'description': 'Help with tasks, planning, and organization',
            'features': ['Task Planning', 'Scheduling', 'Note Taking', 'Reminders']
        }
    }
    
    return jsonify({
        'capabilities': capabilities,
        'version': '1.0.0',
        'last_updated': datetime.utcnow().isoformat()
    })

@ai_assistant_bp.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    try:
        # Test database connection
        db.session.execute('SELECT 1')
        
        return jsonify({
            'status': 'healthy',
            'database': 'connected',
            'ai_service': 'demo_mode',
            'timestamp': datetime.utcnow().isoformat()
        })
    except Exception as e:
        return jsonify({
            'status': 'unhealthy',
            'error': str(e),
            'timestamp': datetime.utcnow().isoformat()
        }), 500

