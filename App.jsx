import { useState, useEffect } from 'react'
import ChatInterface from './components/ChatInterface'
import Sidebar from './components/Sidebar'
import UserSetup from './components/UserSetup'
import { Bot } from 'lucide-react'
import './App.css'

function App() {
  const [user, setUser] = useState(null)
  const [selectedConversationId, setSelectedConversationId] = useState(null)
  const [chatKey, setChatKey] = useState(0) // Force re-render of chat interface

  useEffect(() => {
    // Check if user exists in localStorage
    const savedUser = localStorage.getItem('stan_user')
    if (savedUser) {
      setUser(JSON.parse(savedUser))
    }
  }, [])

  const handleUserCreated = (userData) => {
    setUser(userData)
    localStorage.setItem('stan_user', JSON.stringify(userData))
  }

  const handleNewChat = () => {
    setSelectedConversationId(null)
    setChatKey(prev => prev + 1) // Force re-render to clear chat
  }

  const handleSelectConversation = (conversationId) => {
    setSelectedConversationId(conversationId)
    setChatKey(prev => prev + 1) // Force re-render to load conversation
  }

  if (!user) {
    return <UserSetup onUserCreated={handleUserCreated} />
  }

  return (
    <div className="h-screen bg-gray-50 flex">
      {/* Sidebar */}
      <div className="w-80 border-r bg-white">
        <Sidebar
          userId={user.id}
          onNewChat={handleNewChat}
          onSelectConversation={handleSelectConversation}
          selectedConversationId={selectedConversationId}
        />
      </div>

      {/* Main Chat Area */}
      <div className="flex-1 flex flex-col">
        {/* Header */}
        <div className="bg-white border-b px-6 py-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-3">
              <Bot className="h-8 w-8 text-blue-600" />
              <div>
                <h1 className="text-xl font-semibold">Stan</h1>
                <p className="text-sm text-gray-500">Your Personal AI Assistant</p>
              </div>
            </div>
            <div className="flex items-center gap-2 text-sm text-gray-500">
              <span>Welcome, {user.username}</span>
            </div>
          </div>
        </div>

        {/* Chat Interface */}
        <div className="flex-1 p-6">
          <ChatInterface
            key={chatKey}
            userId={user.id}
            conversationId={selectedConversationId}
          />
        </div>
      </div>
    </div>
  )
}

export default App
