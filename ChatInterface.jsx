import { useState, useRef, useEffect } from 'react'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { ScrollArea } from '@/components/ui/scroll-area'
import { Send, Bot, User, Loader2, Mic } from 'lucide-react'
import VoiceInterface from './VoiceInterface'

const ChatInterface = ({ userId }) => {
  const [messages, setMessages] = useState([])
  const [inputMessage, setInputMessage] = useState('')
  const [isLoading, setIsLoading] = useState(false)
  const [conversationId, setConversationId] = useState(null)
  const [showVoiceInterface, setShowVoiceInterface] = useState(false)
  const messagesEndRef = useRef(null)

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }

  useEffect(() => {
    scrollToBottom()
  }, [messages])

  const sendMessage = async (messageText = inputMessage, messageType = 'text') => {
    if (!messageText.trim() || isLoading) return

    const userMessage = {
      role: 'user',
      content: messageText,
      timestamp: new Date().toISOString(),
      message_type: messageType
    }

    setMessages(prev => [...prev, userMessage])
    if (messageType === 'text') {
      setInputMessage('')
    }
    setIsLoading(true)

    try {
      const response = await fetch('/api/chat', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          user_id: userId,
          conversation_id: conversationId,
          message: messageText,
          message_type: messageType
        }),
      })

      const data = await response.json()

      if (response.ok) {
        setConversationId(data.conversation_id)
        setMessages(prev => [...prev, {
          role: 'assistant',
          content: data.ai_response.content,
          timestamp: data.ai_response.timestamp,
          message_type: 'text'
        }])
      } else {
        setMessages(prev => [...prev, {
          role: 'assistant',
          content: `Error: ${data.error || 'Something went wrong'}`,
          timestamp: new Date().toISOString(),
          isError: true
        }])
      }
    } catch (error) {
      setMessages(prev => [...prev, {
        role: 'assistant',
        content: `Error: ${error.message}`,
        timestamp: new Date().toISOString(),
        isError: true
      }])
    } finally {
      setIsLoading(false)
    }
  }

  const handleVoiceMessage = (voiceData) => {
    // Add both user and AI messages from voice interaction
    const userMessage = {
      role: 'user',
      content: voiceData.userText,
      timestamp: new Date().toISOString(),
      message_type: 'voice'
    }

    const aiMessage = {
      role: 'assistant',
      content: voiceData.aiText,
      timestamp: new Date().toISOString(),
      message_type: 'voice'
    }

    setMessages(prev => [...prev, userMessage, aiMessage])

    // Update conversation ID if new conversation was created
    if (voiceData.conversationId) {
      setConversationId(voiceData.conversationId)
    }
  }

  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      sendMessage()
    }
  }

  return (
    <Card className="h-full flex flex-col">
      <CardHeader>
        <CardTitle className="flex items-center justify-between">
          <div className="flex items-center gap-2">
            <Bot className="h-6 w-6 text-blue-600" />
            Chat with Stan
          </div>
          <Button
            onClick={() => setShowVoiceInterface(!showVoiceInterface)}
            variant="outline"
            size="sm"
            className="flex items-center gap-2"
          >
            <Mic className="h-4 w-4" />
            {showVoiceInterface ? 'Hide Voice' : 'Voice Chat'}
          </Button>
        </CardTitle>
      </CardHeader>
      <CardContent className="flex-1 flex flex-col p-0">
        {showVoiceInterface && (
          <div className="p-4 border-b bg-gray-50">
            <VoiceInterface 
              userId={userId} 
              onVoiceMessage={handleVoiceMessage}
            />
          </div>
        )}
        
        <ScrollArea className="flex-1 p-4">
          <div className="space-y-4">
            {messages.length === 0 && (
              <div className="text-center text-gray-500 py-8">
                <Bot className="h-12 w-12 mx-auto mb-4 text-gray-300" />
                <p>Hello! I'm Stan, your personal AI assistant.</p>
                <p>How can I help you today?</p>
              </div>
            )}
            {messages.map((message, index) => (
              <div
                key={index}
                className={`flex gap-3 ${
                  message.role === 'user' ? 'justify-end' : 'justify-start'
                }`}
              >
                {message.role === 'assistant' && (
                  <div className="flex-shrink-0">
                    <Bot className="h-8 w-8 p-1 bg-blue-100 text-blue-600 rounded-full" />
                  </div>
                )}
                <div
                  className={`max-w-[80%] p-3 rounded-lg ${
                    message.role === 'user'
                      ? 'bg-blue-600 text-white'
                      : message.isError
                      ? 'bg-red-100 text-red-800 border border-red-200'
                      : 'bg-gray-100 text-gray-800'
                  }`}
                >
                  <p className="whitespace-pre-wrap">{message.content}</p>
                  <div className="flex items-center gap-1 text-xs opacity-70 mt-1">
                    {message.message_type === 'voice' && (
                      <Mic className="h-3 w-3" />
                    )}
                    {new Date(message.timestamp).toLocaleTimeString()}
                  </div>
                </div>
                {message.role === 'user' && (
                  <div className="flex-shrink-0">
                    <User className="h-8 w-8 p-1 bg-gray-100 text-gray-600 rounded-full" />
                  </div>
                )}
              </div>
            ))}
            {isLoading && (
              <div className="flex gap-3 justify-start">
                <div className="flex-shrink-0">
                  <Bot className="h-8 w-8 p-1 bg-blue-100 text-blue-600 rounded-full" />
                </div>
                <div className="bg-gray-100 text-gray-800 p-3 rounded-lg">
                  <div className="flex items-center gap-2">
                    <Loader2 className="h-4 w-4 animate-spin" />
                    <span>Stan is thinking...</span>
                  </div>
                </div>
              </div>
            )}
            <div ref={messagesEndRef} />
          </div>
        </ScrollArea>
        <div className="p-4 border-t">
          <div className="flex gap-2">
            <Input
              value={inputMessage}
              onChange={(e) => setInputMessage(e.target.value)}
              onKeyPress={handleKeyPress}
              placeholder="Type your message..."
              disabled={isLoading}
              className="flex-1"
            />
            <Button
              onClick={() => sendMessage()}
              disabled={!inputMessage.trim() || isLoading}
              size="icon"
            >
              <Send className="h-4 w-4" />
            </Button>
          </div>
        </div>
      </CardContent>
    </Card>
  )
}

export default ChatInterface

