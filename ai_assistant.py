from src.models.conversation import Conversation, Message, db
from src.models.user import User
from datetime import datetime
from openai import OpenAI
import os

ai_assistant_bp = Blueprint('ai_assistant', __name__)

# Initialize OpenAI client
client = OpenAI(
    api_key=os.getenv('OPENAI_API_KEY'),
    base_url=os.getenv('OPENAI_API_BASE')
)

@ai_assistant_bp.route('/chat', methods=['POST'])
def chat():
    """Handle chat requests with Stan"""
    data = request.json
    user_id = data.get('user_id')
    conversation_id = data.get('conversation_id')
    message = data.get('message')
    message_type = data.get('message_type', 'text')
    
    if not user_id or not message:
        return jsonify({'error': 'user_id and message are required'}), 400
    
    # Verify user exists
    user = User.query.get(user_id)
    if not user:
        return jsonify({'error': 'User not found'}), 404
    
    # Get or create conversation
    if conversation_id:
        conversation = Conversation.query.get(conversation_id)
        if not conversation or conversation.user_id != user_id:
            return jsonify({'error': 'Conversation not found or access denied'}), 404
    else:
        # Create new conversation
        conversation = Conversation(user_id=user_id, title=message[:50] + '...' if len(message) > 50 else message)
        db.session.add(conversation)
        db.session.flush()  # Get the ID without committing
    
    # Add user message to conversation
    user_message = Message(
        conversation_id=conversation.id,
        role='user',
        content=message,
        message_type=message_type
    )
