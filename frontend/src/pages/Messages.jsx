import React, { useState } from 'react';
import { Search, MoreVertical, Send, Bot } from 'lucide-react';

export default function Messages() {
    const [activeChat, setActiveChat] = useState(null);
    const [messageInput, setMessageInput] = useState('');

    // Mock Data
    const [conversations, setConversations] = useState([
        {
            id: 1,
            name: "Blast Assistant",
            avatar: null, // System bot
            lastMessage: "Welcome to the platform! I'm here to help.",
            time: "Now",
            unread: 1,
            isBot: true,
            messages: [
                { id: 1, text: "Welcome to the platform! I'm here to help.", sender: 'them', time: '10:00 AM' }
            ]
        },
        {
            id: 2,
            name: "Casting Director",
            avatar: "https://images.unsplash.com/photo-1494790108377-be9c29b29330?auto=format&fit=crop&w=64&h=64&q=80",
            lastMessage: "Are you available for the 15th?",
            time: "2m",
            unread: 2,
            isBot: false,
            messages: [
                { id: 1, text: "Hi Sarah, love your portfolio!", sender: 'them', time: '9:30 AM' },
                { id: 2, text: "Are you available for the 15th?", sender: 'them', time: '9:32 AM' }
            ]
        },
        {
            id: 3,
            name: "Agency Rep",
            avatar: "https://images.unsplash.com/photo-1500648767791-00dcc994a43e?auto=format&fit=crop&w=64&h=64&q=80",
            lastMessage: "Payment has been processed.",
            time: "1h",
            unread: 0,
            isBot: false,
            messages: [
                { id: 1, text: "Payment has been processed.", sender: 'them', time: 'Yesterday' }
            ]
        }
    ]);

    const handleSend = (e) => {
        e.preventDefault();
        if (!messageInput.trim() || !activeChat) return;

        const newMessage = {
            id: Date.now(),
            text: messageInput,
            sender: 'me',
            time: 'Now'
        };

        const updatedConversations = conversations.map(conv => {
            if (conv.id === activeChat.id) {
                return {
                    ...conv,
                    messages: [...conv.messages, newMessage],
                    lastMessage: messageInput,
                    time: 'Now'
                };
            }
            return conv;
        });

        setConversations(updatedConversations);
        setActiveChat(updatedConversations.find(c => c.id === activeChat.id));
        setMessageInput('');
    };

    if (activeChat) {
        return (
            <div className="bg-background min-h-screen flex flex-col pb-20">
                {/* Chat Header */}
                <div className="bg-white p-4 border-b border-gray-100 flex items-center justify-between sticky top-0 z-10">
                    <button onClick={() => setActiveChat(null)} className="mr-4 text-sm font-bold">
                        Back
                    </button>
                    <div className="flex flex-col items-center">
                        <span className="font-bold text-sm">{activeChat.name}</span>
                        {activeChat.isBot && <span className="text-[10px] bg-gray-100 px-2 rounded-full text-gray-500">BOT</span>}
                    </div>
                    <MoreVertical className="w-5 h-5 text-gray-400" />
                </div>

                {/* Messages Area */}
                <div className="flex-1 p-4 space-y-4 overflow-y-auto">
                    {activeChat.messages.map(msg => (
                        <div key={msg.id} className={`flex ${msg.sender === 'me' ? 'justify-end' : 'justify-start'}`}>
                            <div className={`max-w-[70%] p-3 rounded-2xl text-sm ${msg.sender === 'me'
                                    ? 'bg-black text-white rounded-br-none'
                                    : 'bg-gray-100 text-gray-800 rounded-bl-none'
                                }`}>
                                {msg.text}
                            </div>
                        </div>
                    ))}
                </div>

                {/* Input Area */}
                <form onSubmit={handleSend} className="p-4 bg-white border-t border-gray-100 flex items-center gap-2 sticky bottom-20">
                    <input
                        type="text"
                        placeholder="Type a message..."
                        className="flex-1 bg-gray-50 border-none rounded-full py-3 px-4 text-sm focus:ring-2 focus:ring-black"
                        value={messageInput}
                        onChange={(e) => setMessageInput(e.target.value)}
                    />
                    <button
                        type="submit"
                        disabled={!messageInput.trim()}
                        className="p-3 bg-black text-white rounded-full disabled:opacity-50 disabled:cursor-not-allowed"
                    >
                        <Send className="w-4 h-4" />
                    </button>
                </form>
            </div>
        );
    }

    return (
        <div className="bg-background min-h-screen pb-20 p-6">
            <div className="mb-6">
                <h1 className="text-2xl font-bold mb-4">Messages</h1>
                <div className="relative">
                    <Search className="absolute left-4 top-3.5 w-5 h-5 text-gray-400" />
                    <input
                        type="text"
                        placeholder="Search conversations..."
                        className="w-full bg-surface border-none rounded-xl py-3 pl-12 pr-4 text-sm focus:ring-2 focus:ring-black transition-all"
                    />
                </div>
            </div>

            <div className="space-y-2">
                {conversations.map(chat => (
                    <div
                        key={chat.id}
                        onClick={() => setActiveChat(chat)}
                        className="flex items-center p-4 bg-white rounded-xl shadow-sm active:scale-98 transition-transform cursor-pointer"
                    >
                        <div className="relative mr-4">
                            {chat.isBot ? (
                                <div className="w-12 h-12 bg-black rounded-full flex items-center justify-center text-white">
                                    <Bot className="w-6 h-6" />
                                </div>
                            ) : (
                                <img src={chat.avatar} alt={chat.name} className="w-12 h-12 rounded-full object-cover" />
                            )}
                            {chat.unread > 0 && (
                                <div className="absolute -top-1 -right-1 w-5 h-5 bg-red-500 rounded-full border-2 border-white flex items-center justify-center text-[10px] text-white font-bold">
                                    {chat.unread}
                                </div>
                            )}
                        </div>
                        <div className="flex-1 min-w-0">
                            <div className="flex justify-between items-baseline mb-1">
                                <h3 className="font-bold text-sm truncate">{chat.name}</h3>
                                <span className="text-xs text-gray-400 whitespace-nowrap ml-2">{chat.time}</span>
                            </div>
                            <p className={`text-sm truncate ${chat.unread > 0 ? 'font-bold text-black' : 'text-gray-500'}`}>
                                {chat.lastMessage}
                            </p>
                        </div>
                    </div>
                ))}
            </div>
        </div>
    );
}
