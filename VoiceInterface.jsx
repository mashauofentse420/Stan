import { useState, useRef, useEffect } from 'react'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Mic, MicOff, Volume2, VolumeX, Loader2 } from 'lucide-react'

const VoiceInterface = ({ userId, onVoiceMessage }) => {
  const [isRecording, setIsRecording] = useState(false)
  const [isProcessing, setIsProcessing] = useState(false)
  const [isPlaying, setIsPlaying] = useState(false)
  const [audioLevel, setAudioLevel] = useState(0)
  const [error, setError] = useState('')
  
  const mediaRecorderRef = useRef(null)
  const audioChunksRef = useRef([])
  const audioContextRef = useRef(null)
  const analyserRef = useRef(null)
  const animationFrameRef = useRef(null)

  useEffect(() => {
    return () => {
      if (animationFrameRef.current) {
        cancelAnimationFrame(animationFrameRef.current)
      }
      if (audioContextRef.current) {
        audioContextRef.current.close()
      }
    }
  }, [])

  const startRecording = async () => {
    try {
      setError('')
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true })
      
      // Set up audio context for visualization
      audioContextRef.current = new AudioContext()
      analyserRef.current = audioContextRef.current.createAnalyser()
      const source = audioContextRef.current.createMediaStreamSource(stream)
      source.connect(analyserRef.current)
      
      analyserRef.current.fftSize = 256
      const bufferLength = analyserRef.current.frequencyBinCount
      const dataArray = new Uint8Array(bufferLength)
      
      const updateAudioLevel = () => {
        analyserRef.current.getByteFrequencyData(dataArray)
        const average = dataArray.reduce((a, b) => a + b) / bufferLength
        setAudioLevel(average / 255 * 100)
        
        if (isRecording) {
          animationFrameRef.current = requestAnimationFrame(updateAudioLevel)
        }
      }
      
      updateAudioLevel()
      
      // Set up media recorder
      mediaRecorderRef.current = new MediaRecorder(stream)
      audioChunksRef.current = []
      
      mediaRecorderRef.current.ondataavailable = (event) => {
        audioChunksRef.current.push(event.data)
      }
      
      mediaRecorderRef.current.onstop = async () => {
        const audioBlob = new Blob(audioChunksRef.current, { type: 'audio/wav' })
        await processVoiceInput(audioBlob)
        
        // Clean up
        stream.getTracks().forEach(track => track.stop())
        if (audioContextRef.current) {
          audioContextRef.current.close()
        }
        setAudioLevel(0)
      }
      
      mediaRecorderRef.current.start()
      setIsRecording(true)
      
    } catch (error) {
      setError('Microphone access denied or not available')
      console.error('Error accessing microphone:', error)
    }
  }

  const stopRecording = () => {
    if (mediaRecorderRef.current && isRecording) {
      mediaRecorderRef.current.stop()
      setIsRecording(false)
      setIsProcessing(true)
    }
  }

  const processVoiceInput = async (audioBlob) => {
    try {
      const formData = new FormData()
      formData.append('audio', audioBlob, 'voice_input.wav')
      formData.append('user_id', userId.toString())
      formData.append('language', 'en')
      
      const response = await fetch('/api/voice-chat', {
        method: 'POST',
        body: formData
      })
      
      const data = await response.json()
      
      if (response.ok) {
        // Play the AI response audio
        const audioData = data.ai_audio
        const audioBlob = new Blob([Uint8Array.from(atob(audioData), c => c.charCodeAt(0))], { type: 'audio/mp3' })
        const audioUrl = URL.createObjectURL(audioBlob)
        
        const audio = new Audio(audioUrl)
        setIsPlaying(true)
        
        audio.onended = () => {
          setIsPlaying(false)
          URL.revokeObjectURL(audioUrl)
        }
        
        audio.onerror = () => {
          setIsPlaying(false)
          URL.revokeObjectURL(audioUrl)
          setError('Error playing audio response')
        }
        
        await audio.play()
        
        // Notify parent component about the voice interaction
        if (onVoiceMessage) {
          onVoiceMessage({
            userText: data.user_text,
            aiText: data.ai_text,
            conversationId: data.conversation_id
          })
        }
        
      } else {
        setError(data.error || 'Voice processing failed')
      }
      
    } catch (error) {
      setError('Network error during voice processing')
      console.error('Voice processing error:', error)
    } finally {
      setIsProcessing(false)
    }
  }

  const testTextToSpeech = async () => {
    try {
      setIsProcessing(true)
      setError('')
      
      const response = await fetch('/api/text-to-speech', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({
          text: "Hello! I'm Stan, your personal AI assistant. I can help you with coding, answer questions, and provide assistance with various tasks.",
          language: 'en'
        })
      })
      
      const data = await response.json()
      
      if (response.ok) {
        const audioData = data.audio_data
        const audioBlob = new Blob([Uint8Array.from(atob(audioData), c => c.charCodeAt(0))], { type: 'audio/mp3' })
        const audioUrl = URL.createObjectURL(audioBlob)
        
        const audio = new Audio(audioUrl)
        setIsPlaying(true)
        
        audio.onended = () => {
          setIsPlaying(false)
          URL.revokeObjectURL(audioUrl)
        }
        
        audio.onerror = () => {
          setIsPlaying(false)
          URL.revokeObjectURL(audioUrl)
          setError('Error playing test audio')
        }
        
        await audio.play()
        
      } else {
        setError(data.error || 'Text-to-speech test failed')
      }
      
    } catch (error) {
      setError('Network error during text-to-speech test')
      console.error('TTS test error:', error)
    } finally {
      setIsProcessing(false)
    }
  }

  return (
    <Card className="w-full">
      <CardHeader>
        <CardTitle className="flex items-center gap-2">
          <Mic className="h-5 w-5" />
          Voice Interface
        </CardTitle>
      </CardHeader>
      <CardContent className="space-y-4">
        {error && (
          <div className="text-red-600 text-sm bg-red-50 p-2 rounded">
            {error}
          </div>
        )}
        
        <div className="flex flex-col items-center space-y-4">
          {/* Audio Level Indicator */}
          {isRecording && (
            <div className="w-full bg-gray-200 rounded-full h-2">
              <div 
                className="bg-blue-600 h-2 rounded-full transition-all duration-100"
                style={{ width: `${audioLevel}%` }}
              />
            </div>
          )}
          
          {/* Recording Button */}
          <Button
            onClick={isRecording ? stopRecording : startRecording}
            disabled={isProcessing || isPlaying}
            size="lg"
            className={`w-20 h-20 rounded-full ${
              isRecording 
                ? 'bg-red-600 hover:bg-red-700 animate-pulse' 
                : 'bg-blue-600 hover:bg-blue-700'
            }`}
          >
            {isProcessing ? (
              <Loader2 className="h-8 w-8 animate-spin" />
            ) : isRecording ? (
              <MicOff className="h-8 w-8" />
            ) : (
              <Mic className="h-8 w-8" />
            )}
          </Button>
          
          <p className="text-sm text-gray-600 text-center">
            {isProcessing 
              ? 'Processing your voice...' 
              : isRecording 
                ? 'Recording... Click to stop'
                : isPlaying
                  ? 'Playing response...'
                  : 'Click to start voice chat'
            }
          </p>
          
          {/* Test TTS Button */}
          <Button
            onClick={testTextToSpeech}
            disabled={isRecording || isProcessing || isPlaying}
            variant="outline"
            className="flex items-center gap-2"
          >
            {isPlaying ? (
              <VolumeX className="h-4 w-4" />
            ) : (
              <Volume2 className="h-4 w-4" />
            )}
            Test Voice Output
          </Button>
        </div>
        
        <div className="text-xs text-gray-500 text-center">
          <p>Voice features require microphone access</p>
          <p>Supported languages: English, Spanish, French, German, Italian, Portuguese</p>
        </div>
      </CardContent>
    </Card>
  )
}

export default VoiceInterface

