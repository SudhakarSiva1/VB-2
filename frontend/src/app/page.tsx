'use client'

import React, { useState } from 'react'
import ChatInterface from '@/components/ChatInterface'
import FileUpload from '@/components/FileUpload'
import VisionUpload from '@/components/VisionUpload'
import Header from '@/components/Header'
import Sidebar from '@/components/Sidebar'
import { MessageSquare, Upload, Eye } from 'lucide-react'

type ActiveTab = 'chat' | 'upload' | 'vision'

export default function Home() {
  const [activeTab, setActiveTab] = useState<ActiveTab>('chat')
  const [sidebarOpen, setSidebarOpen] = useState(false)

  const tabs = [
    {
      id: 'chat' as const,
      label: 'Chat',
      icon: MessageSquare,
      description: 'Ask questions about your documents'
    },
    {
      id: 'upload' as const,
      label: 'Upload',
      icon: Upload,
      description: 'Upload documents for RAG processing'
    },
    {
      id: 'vision' as const,
      label: 'Vision',
      icon: Eye,
      description: 'Analyze images with AI'
    }
  ]

  const renderActiveTab = () => {
    switch (activeTab) {
      case 'chat':
        return <ChatInterface />
      case 'upload':
        return <FileUpload />
      case 'vision':
        return <VisionUpload />
      default:
        return <ChatInterface />
    }
  }

  return (
    <div className="flex h-screen bg-gray-50">
      {/* Sidebar */}
      <Sidebar 
        isOpen={sidebarOpen} 
        onClose={() => setSidebarOpen(false)}
        tabs={tabs}
        activeTab={activeTab}
        onTabChange={setActiveTab}
      />

      {/* Main Content */}
      <div className="flex-1 flex flex-col overflow-hidden">
        {/* Header */}
        <Header 
          onMenuClick={() => setSidebarOpen(true)}
          activeTab={activeTab}
          tabs={tabs}
          onTabChange={setActiveTab}
        />

        {/* Main Content Area */}
        <main className="flex-1 overflow-hidden">
          <div className="h-full max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
            {renderActiveTab()}
          </div>
        </main>
      </div>

      {/* Mobile sidebar overlay */}
      {sidebarOpen && (
        <div 
          className="fixed inset-0 bg-black bg-opacity-50 z-40 lg:hidden"
          onClick={() => setSidebarOpen(false)}
        />
      )}
    </div>
  )
}
