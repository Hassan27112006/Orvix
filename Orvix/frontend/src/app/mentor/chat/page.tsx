"use client";

import { useState, useRef, useEffect } from "react";
import { api } from "@/lib/api";
import { Send, Bot, User, Loader2 } from "lucide-react";
import DashboardLayout from "@/components/DashboardLayout";

interface Message {
  id: string;
  role: "user" | "ai";
  content: string;
}

export default function MentorChatPage() {
  const [messages, setMessages] = useState<Message[]>([
    {
      id: "welcome",
      role: "ai",
      content: "Hello! I am your AI Career Mentor. I can help you with technical skills, interview preparation, and career guidance. What would you like to discuss today?",
    }
  ]);
  const [input, setInput] = useState("");
  const [isLoading, setIsLoading] = useState(false);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const saved = sessionStorage.getItem("mentor_chat_messages");
    if (saved) {
      try {
        const parsed = JSON.parse(saved);
        if (parsed && parsed.length > 0) setMessages(parsed);
      } catch (e) {
        console.error("Failed to parse saved messages", e);
      }
    }
  }, []);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  useEffect(() => {
    sessionStorage.setItem("mentor_chat_messages", JSON.stringify(messages));
    scrollToBottom();
  }, [messages, isLoading]);

  const handleSend = async (e?: React.FormEvent) => {
    if (e) e.preventDefault();
    if (!input.trim() || isLoading) return;

    const userMessage: Message = {
      id: Date.now().toString(),
      role: "user",
      content: input.trim()
    };

    setMessages((prev) => [...prev, userMessage]);
    setInput("");
    setIsLoading(true);

    try {
      const res = await api.post("/api/ai/chat", { message: userMessage.content }, { timeout: 60000 });
      const aiReply: Message = {
        id: (Date.now() + 1).toString(),
        role: "ai",
        content: res.data.reply
      };
      setMessages((prev) => [...prev, aiReply]);
    } catch (error: any) {
      const errorMsg: Message = {
        id: (Date.now() + 1).toString(),
        role: "ai",
        content: error.response?.data?.detail || "AI is currently busy, please try again later."
      };
      setMessages((prev) => [...prev, errorMsg]);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <DashboardLayout>
      <div className="flex flex-col h-[calc(100vh-6rem)] max-w-4xl mx-auto">
        <div className="flex flex-col flex-1 glass-panel rounded-2xl overflow-hidden">
          {/* Header */}
          <div className="p-4 border-b border-white/5 flex items-center">
            <div className="w-10 h-10 rounded-full bg-purple-500/20 flex items-center justify-center mr-3">
              <Bot className="w-6 h-6 text-purple-400" />
            </div>
            <div>
              <h2 className="font-semibold text-white">AI Career Mentor</h2>
              <p className="text-xs text-gray-400">Powered by Gemini</p>
            </div>
          </div>

          {/* Chat Area */}
          <div className="flex-1 overflow-y-auto p-4 space-y-6">
            {messages.map((message) => (
              <div key={message.id} className={`flex ${message.role === "user" ? "justify-end" : "justify-start"}`}>
                <div className={`flex max-w-[85%] ${message.role === "user" ? "flex-row-reverse" : "flex-row"}`}>
                  <div className={`flex-shrink-0 w-8 h-8 rounded-full flex items-center justify-center ${
                    message.role === "user" ? "bg-purple-600 ml-3" : "bg-purple-500/20 mr-3"
                  }`}>
                    {message.role === "user" ? (
                      <User className="w-5 h-5 text-white" />
                    ) : (
                      <Bot className="w-5 h-5 text-purple-400" />
                    )}
                  </div>
                  <div className={`py-3 px-4 rounded-2xl ${
                    message.role === "user"
                      ? "bg-purple-600 text-white rounded-tr-sm"
                      : "bg-white/5 text-gray-200 rounded-tl-sm border border-white/5"
                  }`}>
                    <p className="whitespace-pre-wrap leading-relaxed text-sm">{message.content}</p>
                  </div>
                </div>
              </div>
            ))}

            {isLoading && (
              <div className="flex justify-start">
                <div className="flex max-w-[85%] flex-row">
                  <div className="flex-shrink-0 w-8 h-8 rounded-full flex items-center justify-center bg-purple-500/20 mr-3">
                    <Loader2 className="w-5 h-5 text-purple-400 animate-spin" />
                  </div>
                  <div className="py-3 px-4 rounded-2xl bg-white/5 rounded-tl-sm border border-white/5 flex items-center space-x-2">
                    <div className="w-2 h-2 rounded-full bg-purple-400 animate-pulse"></div>
                    <div className="w-2 h-2 rounded-full bg-purple-400 animate-pulse" style={{ animationDelay: '150ms' }}></div>
                    <div className="w-2 h-2 rounded-full bg-purple-400 animate-pulse" style={{ animationDelay: '300ms' }}></div>
                  </div>
                </div>
              </div>
            )}
            <div ref={messagesEndRef} />
          </div>

          {/* Input Area */}
          <div className="p-4 border-t border-white/5">
            <form onSubmit={handleSend} className="relative flex items-center">
              <input
                type="text"
                value={input}
                onChange={(e) => setInput(e.target.value)}
                placeholder="Ask me anything about your career path..."
                className="w-full bg-white/5 border border-white/10 text-white rounded-full pl-4 pr-12 py-3 text-sm focus:outline-none focus:ring-1 focus:ring-purple-500 focus:border-purple-500 transition-all placeholder:text-gray-500"
                disabled={isLoading}
              />
              <button
                type="submit"
                disabled={!input.trim() || isLoading}
                className="absolute right-2 p-2 btn-primary !rounded-full !px-2 !py-2 disabled:opacity-40 disabled:cursor-not-allowed"
              >
                <Send className="w-4 h-4" />
              </button>
            </form>
            <p className="text-center mt-2 text-[10px] text-gray-500">
              AI mentors can make mistakes. Consider verifying important career decisions.
            </p>
          </div>
        </div>
      </div>
    </DashboardLayout>
  );
}
