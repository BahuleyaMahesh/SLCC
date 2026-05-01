import React, { useState, useEffect, useRef } from 'react';
import axios from 'axios';
import { 
  ShieldAlert, ShieldCheck, Shield, Activity, 
  Wind, Thermometer, AlertTriangle, Lightbulb, 
  CheckCircle, FileText, Mic, MicOff, Camera, 
  Volume2, VolumeX, MessageSquare, Send, X
} from 'lucide-react';

const API_BASE_URL = 'http://localhost:8000';

const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;

function App() {
  const [data, setData] = useState(null);
  const [alerts, setAlerts] = useState([]);
  const [recommendations, setRecommendations] = useState('');
  
  // Unified Assistant State
  const [chatHistory, setChatHistory] = useState([]);
  const [inputText, setInputText] = useState('');
  const [attachedImage, setAttachedImage] = useState(null);
  const [isListening, setIsListening] = useState(false);
  const [isSpeaking, setIsSpeaking] = useState(false);
  const [voiceEnabled, setVoiceEnabled] = useState(true);
  const [isThinking, setIsThinking] = useState(false);
  
  const recognitionRef = useRef(null);
  const chatEndRef = useRef(null);

  useEffect(() => {
    const fetchData = async () => {
      try {
        const [statusRes, alertsRes, recsRes] = await Promise.all([
          axios.get(`${API_BASE_URL}/latest-status`),
          axios.get(`${API_BASE_URL}/alerts`),
          axios.get(`${API_BASE_URL}/recommendations`)
        ]);
        
        if (statusRes.data.status !== "waiting_for_data") {
          setData(statusRes.data);
        }
        setAlerts(alertsRes.data);
        setRecommendations(recsRes.data.recommendations);
      } catch (error) {
        console.error("Error fetching data:", error);
      }
    };

    fetchData();
    const interval = setInterval(fetchData, 2000); 
    return () => clearInterval(interval);
  }, []);

  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [chatHistory, isThinking]);

  // --- Voice Assistant Logic ---
  useEffect(() => {
    if (SpeechRecognition) {
      recognitionRef.current = new SpeechRecognition();
      recognitionRef.current.continuous = false;
      recognitionRef.current.interimResults = true;
      recognitionRef.current.lang = 'en-US';

      recognitionRef.current.onresult = (event) => {
        let interimTranscript = '';
        let finalTranscript = '';
        for (let i = event.resultIndex; i < event.results.length; ++i) {
          if (event.results[i].isFinal) {
            finalTranscript += event.results[i][0].transcript;
          } else {
            interimTranscript += event.results[i][0].transcript;
          }
        }
        if (finalTranscript) {
          setInputText((prev) => prev + (prev ? ' ' : '') + finalTranscript);
        }
      };

      recognitionRef.current.onerror = (event) => {
        console.error("Speech recognition error", event.error);
        setIsListening(false);
      };

      recognitionRef.current.onend = () => {
        setIsListening(false);
      };
    }
  }, []);

  const toggleListening = () => {
    if (isListening) {
      recognitionRef.current?.stop();
      setIsListening(false);
    } else {
      recognitionRef.current?.start();
      setIsListening(true);
    }
  };

  const handleImageUpload = (event) => {
    const file = event.target.files[0];
    if (!file) return;

    const reader = new FileReader();
    reader.onloadend = () => {
      setAttachedImage(reader.result);
    };
    reader.readAsDataURL(file);
  };

  const removeImage = () => {
    setAttachedImage(null);
  };

  const speakText = (text) => {
    if ('speechSynthesis' in window) {
      window.speechSynthesis.cancel();
      const utterance = new SpeechSynthesisUtterance(text);
      utterance.onstart = () => setIsSpeaking(true);
      utterance.onend = () => setIsSpeaking(false);
      window.speechSynthesis.speak(utterance);
    }
  };

  const toggleVoiceOutput = () => {
    if (voiceEnabled) {
      window.speechSynthesis?.cancel();
      setIsSpeaking(false);
    }
    setVoiceEnabled(!voiceEnabled);
  };

  const handleSendMessage = async () => {
    if (!inputText.trim() && !attachedImage) return;

    const userMessage = inputText;
    const imagePayload = attachedImage;
    
    // Add User message to UI
    const newHistory = [...chatHistory, { role: 'user', content: userMessage, image: imagePayload }];
    setChatHistory(newHistory);
    setInputText('');
    setAttachedImage(null);
    setIsThinking(true);

    try {
      const res = await axios.post(`${API_BASE_URL}/chat`, { 
        message: userMessage,
        base64_image: imagePayload
      });
      const aiResponse = res.data.response;
      
      setChatHistory([...newHistory, { role: 'ai', content: aiResponse }]);
      
      if (voiceEnabled) {
        speakText(aiResponse);
      }
    } catch (error) {
      console.error("Chat error:", error);
      setChatHistory([...newHistory, { role: 'ai', content: "Sorry, I am having trouble connecting to my brain." }]);
    } finally {
      setIsThinking(false);
    }
  };

  const handleAlertFeedback = async (id, approved) => {
    try {
      await axios.post(`${API_BASE_URL}/human-feedback/${id}?approved=${approved}`);
      const alertsRes = await axios.get(`${API_BASE_URL}/alerts`);
      setAlerts(alertsRes.data);
    } catch (error) {
      console.error("Error submitting feedback:", error);
    }
  };

  if (!data) {
    return (
      <div className="flex items-center justify-center h-screen bg-gray-950 text-white">
        <div className="flex flex-col items-center animate-pulse">
          <Activity className="w-16 h-16 text-blue-500 mb-4" />
          <h1 className="text-2xl font-bold tracking-widest">AWAITING SENSOR DATA</h1>
          <p className="text-gray-500 mt-2">Make sure ESP32 or Sensor Simulator is running</p>
        </div>
      </div>
    );
  }

  const getBSLColor = (level) => {
    switch(level) {
      case 1: return 'text-green-500 border-green-500 bg-green-500/10';
      case 2: return 'text-yellow-500 border-yellow-500 bg-yellow-500/10';
      case 3: return 'text-red-500 border-red-500 bg-red-500/10';
      default: return 'text-gray-500 border-gray-500 bg-gray-500/10';
    }
  };

  return (
    <div className="min-h-screen bg-gray-950 text-gray-100 p-6 font-sans flex flex-col">
      
      {/* Header */}
      <header className="flex justify-between items-center border-b border-gray-800 pb-6 mb-8 flex-shrink-0">
        <div className="flex items-center gap-3">
          <Shield className="w-10 h-10 text-blue-500" />
          <div>
            <h1 className="text-3xl font-bold bg-gradient-to-r from-blue-400 to-emerald-400 bg-clip-text text-transparent">
              BIOSAFETY COMPLIANCE & HAZARD PREDICTION
            </h1>
            <p className="text-sm text-gray-400 uppercase tracking-widest">Multimodal Monitoring System</p>
          </div>
        </div>
        <div className={`px-6 py-2 rounded-full border-2 flex items-center gap-2 ${getBSLColor(data.analysis.bsl_level)}`}>
          {data.analysis.bsl_level === 1 ? <ShieldCheck className="w-5 h-5"/> : <ShieldAlert className="w-5 h-5 animate-pulse"/>}
          <span className="font-bold text-lg">BSL-{data.analysis.bsl_level}</span>
        </div>
      </header>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8 flex-1 min-h-0">
        
        {/* Left Column: Sensors, AI Recs, Ethics, Alerts */}
        <div className="lg:col-span-2 flex flex-col gap-8 overflow-y-auto pr-2 pb-4">
          
          {/* Sensors Grid */}
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4 flex-shrink-0">
            <SensorCard title="Temperature" value={`${data.sensor_data.temperature}°C`} icon={<Thermometer className="w-6 h-6 text-orange-400"/>} isDanger={data.sensor_data.temperature > 28} />
            <SensorCard title="Humidity" value={`${data.sensor_data.humidity}%`} icon={<Wind className="w-6 h-6 text-blue-400"/>} isDanger={data.sensor_data.humidity > 70} />
            <SensorCard title="Gas Level" value={data.sensor_data.gas_level} icon={<Activity className="w-6 h-6 text-purple-400"/>} isDanger={data.sensor_data.gas_level > 400} />
            <SensorCard title="PM 2.5" value={`${data.sensor_data.pm2_5} µg/m³`} icon={<Wind className="w-6 h-6 text-teal-400"/>} isDanger={data.sensor_data.pm2_5 > 50} />
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-8 flex-shrink-0">
            {/* AI Recommendations */}
            <div className="bg-gray-900 border border-gray-800 rounded-xl p-6 shadow-lg">
              <div className="flex items-center gap-2 mb-4">
                <Lightbulb className="w-6 h-6 text-yellow-400" />
                <h2 className="text-xl font-bold">AI Safety Recommendations</h2>
              </div>
              {data.analysis.severity === "Low" ? (
                <p className="text-green-400 flex items-center gap-2"><CheckCircle className="w-5 h-5"/> Lab is currently operating safely.</p>
              ) : (
                <div className="bg-blue-950/30 p-4 rounded-lg border border-blue-900">
                  <p className="whitespace-pre-wrap text-blue-200">{recommendations}</p>
                </div>
              )}
            </div>

            {/* Ethics Layer */}
            <div className="bg-gray-900 border border-gray-800 rounded-xl p-6">
              <div className="flex items-center gap-2 mb-4">
                <FileText className="w-6 h-6 text-emerald-400" />
                <h2 className="text-xl font-bold">Ethics & Transparency</h2>
              </div>
              <div className="grid grid-cols-2 gap-4 mb-4">
                <div className="p-3 bg-gray-950 rounded border border-gray-800">
                  <p className="text-xs text-gray-500">Ethical Risk Score</p>
                  <p className={`text-2xl font-bold mt-1 ${data.ethics.ethical_risk_score > 0.5 ? 'text-red-400' : 'text-green-400'}`}>{data.ethics.ethical_risk_score.toFixed(2)}</p>
                </div>
                <div className="p-3 bg-gray-950 rounded border border-gray-800 flex items-center">
                  <p className="text-xs text-emerald-400 flex items-center gap-1"><ShieldCheck className="w-4 h-4"/> PII Stripped</p>
                </div>
              </div>
              <div className="p-3 bg-gray-950 rounded border border-gray-800 text-xs text-gray-400 font-mono">
                {data.ethics.transparency_rationale}
              </div>
            </div>
          </div>

          {/* Active Alerts */}
          <div className="bg-gray-900 border border-gray-800 rounded-xl p-6 flex-1 flex flex-col min-h-[250px]">
            <div className="flex items-center justify-between mb-4">
              <div className="flex items-center gap-2">
                <AlertTriangle className="w-6 h-6 text-red-500" />
                <h2 className="text-xl font-bold">Active Alerts</h2>
              </div>
              <span className="bg-red-500 text-white text-xs px-2 py-1 rounded-full font-bold">
                {alerts.filter(a => !a.resolved).length} Pending
              </span>
            </div>
            
            <div className="flex-1 overflow-y-auto space-y-3 pr-2">
              {alerts.length === 0 ? (
                <p className="text-gray-500 text-center mt-10">No recent alerts.</p>
              ) : (
                alerts.map(alert => (
                  <div key={alert.id} className={`p-3 rounded-lg border ${alert.resolved ? 'bg-gray-950 border-gray-800 opacity-60' : 'bg-red-950/30 border-red-900'} flex justify-between items-center`}>
                    <div>
                      <p className="text-xs text-gray-400 mb-1">{new Date(alert.timestamp).toLocaleTimeString()}</p>
                      <p className={`text-sm font-medium ${alert.resolved ? 'text-gray-400' : 'text-red-200'}`}>{alert.message}</p>
                    </div>
                    {!alert.resolved && (
                      <div className="flex gap-2 shrink-0 ml-4">
                        <button onClick={() => handleAlertFeedback(alert.id, true)} className="bg-green-600 hover:bg-green-500 text-white text-xs px-3 py-1.5 rounded">Ack</button>
                        <button onClick={() => handleAlertFeedback(alert.id, false)} className="bg-gray-700 hover:bg-gray-600 text-white text-xs px-3 py-1.5 rounded">False</button>
                      </div>
                    )}
                  </div>
                ))
              )}
            </div>
          </div>

        </div>

        {/* Right Column: Unified Multimodal Assistant */}
        <div className="bg-gray-900 border border-gray-800 rounded-xl flex flex-col h-full overflow-hidden shadow-2xl">
          {/* Header */}
          <div className="flex items-center justify-between p-4 border-b border-gray-800 bg-gray-900/50 backdrop-blur shrink-0">
            <div className="flex items-center gap-2">
              <MessageSquare className="w-6 h-6 text-cyan-400" />
              <h2 className="text-lg font-bold">BioGuard Assistant</h2>
            </div>
            <button onClick={toggleVoiceOutput} className="text-gray-400 hover:text-white transition" title="Toggle Voice Output">
              {voiceEnabled ? <Volume2 className={`w-5 h-5 ${isSpeaking ? 'text-green-400 animate-pulse' : ''}`} /> : <VolumeX className="w-5 h-5 text-red-400" />}
            </button>
          </div>
          
          {/* Chat History */}
          <div className="flex-1 overflow-y-auto p-4 space-y-4">
            {chatHistory.length === 0 ? (
              <div className="h-full flex flex-col items-center justify-center text-center text-gray-500 p-6">
                <Shield className="w-12 h-12 text-gray-800 mb-4" />
                <p>I am monitoring the lab.<br/>You can type, speak, or upload an image to ask for safety guidance.</p>
              </div>
            ) : (
              chatHistory.map((msg, idx) => (
                <div key={idx} className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}>
                  <div className={`p-3 rounded-2xl max-w-[85%] ${msg.role === 'user' ? 'bg-cyan-900/40 border border-cyan-800 rounded-br-sm' : 'bg-gray-800 border border-gray-700 rounded-bl-sm'}`}>
                    {msg.image && (
                      <img src={msg.image} alt="Uploaded attachment" className="w-full max-h-48 object-cover rounded-lg mb-2 border border-gray-700" />
                    )}
                    {msg.content && <p className={`text-sm ${msg.role === 'user' ? 'text-cyan-100' : 'text-gray-200'} whitespace-pre-wrap`}>{msg.content}</p>}
                  </div>
                </div>
              ))
            )}
            {isThinking && (
              <div className="flex justify-start">
                <div className="p-3 bg-gray-800 rounded-2xl rounded-bl-sm border border-gray-700">
                  <div className="flex gap-1">
                    <span className="w-2 h-2 bg-gray-500 rounded-full animate-bounce"></span>
                    <span className="w-2 h-2 bg-gray-500 rounded-full animate-bounce" style={{ animationDelay: '0.2s' }}></span>
                    <span className="w-2 h-2 bg-gray-500 rounded-full animate-bounce" style={{ animationDelay: '0.4s' }}></span>
                  </div>
                </div>
              </div>
            )}
            <div ref={chatEndRef} />
          </div>
          
          {/* Input Area */}
          <div className="p-4 bg-gray-950 border-t border-gray-800 shrink-0">
            {/* Image Attachment Preview */}
            {attachedImage && (
              <div className="relative inline-block mb-3">
                <img src={attachedImage} alt="Preview" className="h-16 w-16 object-cover rounded border border-gray-600" />
                <button onClick={removeImage} className="absolute -top-2 -right-2 bg-gray-800 hover:bg-red-500 rounded-full p-1 border border-gray-600 text-white transition">
                  <X className="w-3 h-3" />
                </button>
              </div>
            )}
            
            <div className="flex items-end gap-2 bg-gray-900 p-2 rounded-xl border border-gray-700 focus-within:border-cyan-500 transition">
              {/* Image Upload Button */}
              <label className="cursor-pointer p-2 text-gray-400 hover:text-cyan-400 hover:bg-gray-800 rounded-lg transition" title="Attach Image">
                <Camera className="w-5 h-5" />
                <input type="file" accept="image/*" className="hidden" onChange={handleImageUpload} />
              </label>

              {/* Text Input */}
              <textarea 
                className="flex-1 bg-transparent text-sm text-gray-100 placeholder-gray-500 resize-none outline-none max-h-32 min-h-[40px] py-2"
                placeholder={isListening ? "Listening..." : "Type, speak, or upload image..."}
                value={inputText}
                onChange={(e) => setInputText(e.target.value)}
                onKeyDown={(e) => {
                  if (e.key === 'Enter' && !e.shiftKey) {
                    e.preventDefault();
                    handleSendMessage();
                  }
                }}
              />

              {/* Voice Button */}
              <button 
                onClick={toggleListening}
                className={`p-2 rounded-lg transition ${isListening ? 'text-red-400 bg-red-900/30 animate-pulse' : 'text-gray-400 hover:text-cyan-400 hover:bg-gray-800'}`}
                title="Voice Input"
              >
                {isListening ? <MicOff className="w-5 h-5" /> : <Mic className="w-5 h-5" />}
              </button>

              {/* Send Button */}
              <button 
                onClick={handleSendMessage}
                disabled={!inputText.trim() && !attachedImage}
                className="p-2 bg-cyan-600 hover:bg-cyan-500 disabled:opacity-50 disabled:cursor-not-allowed text-white rounded-lg transition"
                title="Send Message"
              >
                <Send className="w-5 h-5" />
              </button>
            </div>
          </div>
          
        </div>

      </div>
    </div>
  );
}

function SensorCard({ title, value, icon, isDanger }) {
  return (
    <div className={`p-4 rounded-xl border ${isDanger ? 'bg-red-950/20 border-red-900/50' : 'bg-gray-900 border-gray-800'} transition-colors duration-500`}>
      <div className="flex items-center gap-2 mb-2">
        {icon}
        <h3 className="text-gray-400 text-sm font-medium">{title}</h3>
      </div>
      <p className={`text-3xl font-bold tracking-tight ${isDanger ? 'text-red-400 animate-pulse' : 'text-gray-100'}`}>
        {value}
      </p>
    </div>
  );
}

export default App;
