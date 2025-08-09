'use client'

import React, { useState, useCallback } from 'react'
import { useDropzone } from 'react-dropzone'
import { Eye, Upload, Image as ImageIcon, Send, Loader2, Copy, Download } from 'lucide-react'
import { motion, AnimatePresence } from 'framer-motion'
import toast from 'react-hot-toast'
import { visionAPI } from '@/lib/api'

interface VisionResult {
  id: string
  image: File
  imageUrl: string
  prompt: string
  response: string
  timestamp: Date
}

const VisionUpload: React.FC = () => {
  const [selectedImage, setSelectedImage] = useState<File | null>(null)
  const [imagePreview, setImagePreview] = useState<string | null>(null)
  const [prompt, setPrompt] = useState('')
  const [isAnalyzing, setIsAnalyzing] = useState(false)
  const [results, setResults] = useState<VisionResult[]>([])

  const onDrop = useCallback((acceptedFiles: File[]) => {
    if (acceptedFiles.length === 0) return

    const file = acceptedFiles[0]
    setSelectedImage(file)

    // Create preview
    const reader = new FileReader()
    reader.onload = (e) => {
      setImagePreview(e.target?.result as string)
    }
    reader.readAsDataURL(file)
  }, [])

  const {
    getRootProps,
    getInputProps,
    isDragActive,
    isDragReject,
  } = useDropzone({
    onDrop,
    accept: {
      'image/jpeg': ['.jpg', '.jpeg'],
      'image/png': ['.png'],
      'image/webp': ['.webp'],
    },
    maxSize: 10 * 1024 * 1024, // 10MB
    multiple: false,
    disabled: isAnalyzing,
  })

  const handleAnalyze = async () => {
    if (!selectedImage || !prompt.trim()) {
      toast.error('Please select an image and enter a prompt')
      return
    }

    setIsAnalyzing(true)

    try {
      const response = await visionAPI.analyzeImage(selectedImage, prompt.trim())
      
      const newResult: VisionResult = {
        id: Date.now().toString(),
        image: selectedImage,
        imageUrl: imagePreview!,
        prompt: prompt.trim(),
        response: response.response,
        timestamp: new Date(),
      }

      setResults(prev => [newResult, ...prev])
      setPrompt('')
      toast.success('Image analyzed successfully!')
    } catch (error: any) {
      console.error('Vision analysis error:', error)
      toast.error('Failed to analyze image. Please try again.')
    } finally {
      setIsAnalyzing(false)
    }
  }

  const copyToClipboard = async (text: string) => {
    try {
      await navigator.clipboard.writeText(text)
      toast.success('Copied to clipboard!')
    } catch (error) {
      toast.error('Failed to copy text')
    }
  }

  const downloadResult = (result: VisionResult) => {
    const content = `Image: ${result.image.name}\nPrompt: ${result.prompt}\nResponse: ${result.response}\nTimestamp: ${result.timestamp.toLocaleString()}`
    
    const blob = new Blob([content], { type: 'text/plain' })
    const url = URL.createObjectURL(blob)
    
    const a = document.createElement('a')
    a.href = url
    a.download = `vision-analysis-${result.id}.txt`
    document.body.appendChild(a)
    a.click()
    document.body.removeChild(a)
    URL.revokeObjectURL(url)
  }

  const clearImage = () => {
    setSelectedImage(null)
    setImagePreview(null)
    setPrompt('')
  }

  return (
    <div className="max-w-6xl mx-auto space-y-6">
      {/* Header */}
      <div className="text-center">
        <h2 className="text-2xl font-bold text-gray-900 mb-2">
          Vision Analysis
        </h2>
        <p className="text-gray-600">
          Upload images and ask questions about them using GPT-4 Vision
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Upload Section */}
        <div className="space-y-6">
          {/* Image Upload */}
          {!selectedImage ? (
            <motion.div
              {...getRootProps()}
              className={`
                border-2 border-dashed rounded-xl p-8 text-center cursor-pointer transition-all duration-200
                ${isDragActive && !isDragReject
                  ? 'border-primary-500 bg-primary-50'
                  : isDragReject
                  ? 'border-red-500 bg-red-50'
                  : 'border-gray-300 bg-gray-50 hover:border-primary-400 hover:bg-primary-50'
                }
                ${isAnalyzing ? 'opacity-50 cursor-not-allowed' : ''}
              `}
              whileHover={{ scale: isAnalyzing ? 1 : 1.02 }}
              whileTap={{ scale: isAnalyzing ? 1 : 0.98 }}
            >
              <input {...getInputProps()} />
              
              <div className="space-y-4">
                <div className="mx-auto w-16 h-16 bg-primary-100 rounded-full flex items-center justify-center">
                  <ImageIcon className="h-8 w-8 text-primary-600" />
                </div>
                
                <div>
                  <h3 className="text-lg font-medium text-gray-900 mb-2">
                    {isDragActive
                      ? isDragReject
                        ? 'Image type not supported'
                        : 'Drop image here'
                      : 'Drag & drop an image'
                    }
                  </h3>
                  <p className="text-gray-600">
                    or <span className="text-primary-600 font-medium">browse files</span>
                  </p>
                </div>
                
                <div className="text-sm text-gray-500">
                  <p>Supports: JPG, PNG, WEBP</p>
                  <p>Max file size: 10MB</p>
                </div>
              </div>
            </motion.div>
          ) : (
            /* Image Preview */
            <div className="bg-white rounded-xl shadow-sm border border-gray-200 overflow-hidden">
              <div className="relative">
                <img
                  src={imagePreview!}
                  alt="Preview"
                  className="w-full h-64 object-cover"
                />
                <button
                  onClick={clearImage}
                  className="absolute top-2 right-2 p-2 bg-red-600 text-white rounded-full hover:bg-red-700 transition-colors"
                  disabled={isAnalyzing}
                >
                  <Upload className="h-4 w-4" />
                </button>
              </div>
              <div className="p-4">
                <p className="text-sm text-gray-600 truncate">
                  {selectedImage.name}
                </p>
                <p className="text-xs text-gray-500">
                  {(selectedImage.size / 1024 / 1024).toFixed(2)} MB
                </p>
              </div>
            </div>
          )}

          {/* Prompt Input */}
          {selectedImage && (
            <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-6">
              <h3 className="text-lg font-medium text-gray-900 mb-4">
                Ask about the image
              </h3>
              
              <div className="space-y-4">
                <textarea
                  value={prompt}
                  onChange={(e) => setPrompt(e.target.value)}
                  placeholder="What do you want to know about this image? e.g., 'Describe what you see', 'What objects are in this image?', 'What is the mood of this image?'"
                  className="w-full p-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-transparent resize-none"
                  rows={4}
                  disabled={isAnalyzing}
                />
                
                <button
                  onClick={handleAnalyze}
                  disabled={!prompt.trim() || isAnalyzing}
                  className="w-full btn-primary flex items-center justify-center space-x-2"
                >
                  {isAnalyzing ? (
                    <>
                      <Loader2 className="h-5 w-5 animate-spin" />
                      <span>Analyzing...</span>
                    </>
                  ) : (
                    <>
                      <Eye className="h-5 w-5" />
                      <span>Analyze Image</span>
                    </>
                  )}
                </button>
              </div>

              {/* Quick Prompts */}
              <div className="mt-4">
                <p className="text-sm text-gray-600 mb-2">Quick prompts:</p>
                <div className="flex flex-wrap gap-2">
                  {[
                    'Describe this image in detail',
                    'What objects do you see?',
                    'What is the setting or location?',
                    'What colors are prominent?',
                    'What is the mood or atmosphere?',
                  ].map((quickPrompt) => (
                    <button
                      key={quickPrompt}
                      onClick={() => setPrompt(quickPrompt)}
                      className="text-xs px-3 py-1 bg-gray-100 text-gray-700 rounded-full hover:bg-gray-200 transition-colors"
                      disabled={isAnalyzing}
                    >
                      {quickPrompt}
                    </button>
                  ))}
                </div>
              </div>
            </div>
          )}
        </div>

        {/* Results Section */}
        <div className="space-y-6">
          <h3 className="text-lg font-medium text-gray-900">
            Analysis Results
          </h3>
          
          {results.length === 0 ? (
            <div className="bg-gray-50 rounded-xl p-8 text-center">
              <Eye className="h-12 w-12 text-gray-400 mx-auto mb-4" />
              <p className="text-gray-600">
                Upload an image and ask a question to see analysis results here
              </p>
            </div>
          ) : (
            <div className="space-y-4">
              <AnimatePresence>
                {results.map((result) => (
                  <motion.div
                    key={result.id}
                    initial={{ opacity: 0, y: 20 }}
                    animate={{ opacity: 1, y: 0 }}
                    exit={{ opacity: 0, y: -20 }}
                    className="bg-white rounded-xl shadow-sm border border-gray-200 p-6"
                  >
                    <div className="flex items-start justify-between mb-4">
                      <div className="flex items-center space-x-3">
                        <img
                          src={result.imageUrl}
                          alt="Analyzed"
                          className="w-12 h-12 object-cover rounded-lg"
                        />
                        <div>
                          <h4 className="font-medium text-gray-900 text-sm">
                            {result.image.name}
                          </h4>
                          <p className="text-xs text-gray-500">
                            {result.timestamp.toLocaleString()}
                          </p>
                        </div>
                      </div>
                      
                      <div className="flex items-center space-x-2">
                        <button
                          onClick={() => copyToClipboard(result.response)}
                          className="p-2 text-gray-400 hover:text-gray-600 transition-colors"
                          title="Copy response"
                        >
                          <Copy className="h-4 w-4" />
                        </button>
                        <button
                          onClick={() => downloadResult(result)}
                          className="p-2 text-gray-400 hover:text-gray-600 transition-colors"
                          title="Download result"
                        >
                          <Download className="h-4 w-4" />
                        </button>
                      </div>
                    </div>
                    
                    <div className="space-y-3">
                      <div>
                        <p className="text-sm font-medium text-gray-900 mb-1">
                          Question:
                        </p>
                        <p className="text-sm text-gray-700 bg-gray-50 p-3 rounded-lg">
                          {result.prompt}
                        </p>
                      </div>
                      
                      <div>
                        <p className="text-sm font-medium text-gray-900 mb-1">
                          Answer:
                        </p>
                        <div className="text-sm text-gray-700 bg-primary-50 p-3 rounded-lg leading-relaxed">
                          {result.response}
                        </div>
                      </div>
                    </div>
                  </motion.div>
                ))}
              </AnimatePresence>
            </div>
          )}
        </div>
      </div>

      {/* Instructions */}
      <div className="bg-purple-50 border border-purple-200 rounded-lg p-6">
        <h4 className="text-sm font-medium text-purple-900 mb-2">
          Vision Analysis Features:
        </h4>
        <ul className="text-sm text-purple-800 space-y-1">
          <li>• Upload JPG, PNG, or WEBP images up to 10MB</li>
          <li>• Ask detailed questions about image content, objects, settings, colors, etc.</li>
          <li>• Get comprehensive AI-powered analysis using GPT-4 Vision</li>
          <li>• Copy responses or download analysis results</li>
          <li>• Perfect for image description, object detection, and scene analysis</li>
        </ul>
      </div>
    </div>
  )
}

export default VisionUpload
