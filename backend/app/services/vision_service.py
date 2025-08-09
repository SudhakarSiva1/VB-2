import os
import base64
import tempfile
from typing import Optional
from fastapi import UploadFile
import openai
from loguru import logger
from PIL import Image
import io

class VisionService:
    """Service for image analysis using OpenAI GPT-4 Vision"""
    
    def __init__(self):
        """Initialize vision service with OpenAI client"""
        self.client = openai.AsyncOpenAI(
            api_key=os.getenv("OPENAI_API_KEY")
        )
        self.vision_model = os.getenv("VISION_MODEL", "gpt-4-vision-preview")
        self.max_tokens = int(os.getenv("MAX_TOKENS", 2048))
        self.supported_formats = {'.jpg', '.jpeg', '.png', '.webp'}
        self.max_image_size = 10 * 1024 * 1024  # 10MB
    
    async def analyze_image(
        self, 
        file: UploadFile, 
        prompt: str,
        max_tokens: Optional[int] = None
    ) -> str:
        """
        Analyze image using GPT-4 Vision
        
        Args:
            file: Uploaded image file
            prompt: User's question about the image
            max_tokens: Maximum tokens for response
            
        Returns:
            AI analysis of the image
        """
        try:
            # Validate image
            await self._validate_image(file)
            
            # Read and process image
            image_content = await file.read()
            
            # Optimize image if needed
            processed_image = await self._process_image(image_content)
            
            # Encode image to base64
            base64_image = base64.b64encode(processed_image).decode('utf-8')
            
            # Create vision request
            response = await self.client.chat.completions.create(
                model=self.vision_model,
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "text",
                                "text": prompt
                            },
                            {
                                "type": "image_url",
                                "image_url": {
                                    "url": f"data:image/jpeg;base64,{base64_image}",
                                    "detail": "high"
                                }
                            }
                        ]
                    }
                ],
                max_tokens=max_tokens or self.max_tokens,
                temperature=0.7
            )
            
            analysis = response.choices[0].message.content
            logger.info(f"Vision analysis completed for {file.filename}")
            
            return analysis
            
        except Exception as e:
            logger.error(f"Error analyzing image {file.filename}: {str(e)}")
            raise Exception(f"Vision analysis failed: {str(e)}")
    
    async def _validate_image(self, file: UploadFile):
        """Validate uploaded image file"""
        # Check file extension
        file_extension = self._get_file_extension(file.filename)
        if file_extension not in self.supported_formats:
            raise ValueError(
                f"Unsupported image format: {file_extension}. "
                f"Supported formats: {', '.join(self.supported_formats)}"
            )
        
        # Check file size
        file.file.seek(0, 2)  # Seek to end
        size = file.file.tell()
        file.file.seek(0)  # Reset to beginning
        
        if size > self.max_image_size:
            raise ValueError(
                f"Image too large: {size / (1024*1024):.1f}MB. "
                f"Maximum size: {self.max_image_size / (1024*1024)}MB"
            )
    
    async def _process_image(self, image_content: bytes) -> bytes:
        """
        Process and optimize image for vision analysis
        
        Args:
            image_content: Raw image bytes
            
        Returns:
            Processed image bytes
        """
        try:
            # Open image with PIL
            image = Image.open(io.BytesIO(image_content))
            
            # Convert to RGB if needed
            if image.mode != 'RGB':
                image = image.convert('RGB')
            
            # Resize if too large (OpenAI Vision has size limits)
            max_dimension = 2048
            if max(image.size) > max_dimension:
                # Calculate new size maintaining aspect ratio
                ratio = max_dimension / max(image.size)
                new_size = tuple(int(dim * ratio) for dim in image.size)
                image = image.resize(new_size, Image.Resampling.LANCZOS)
                logger.info(f"Resized image to {new_size}")
            
            # Compress image to reduce size
            output = io.BytesIO()
            image.save(
                output, 
                format='JPEG', 
                quality=85, 
                optimize=True
            )
            
            processed_content = output.getvalue()
            
            # Log compression results
            original_size = len(image_content)
            processed_size = len(processed_content)
            compression_ratio = processed_size / original_size
            
            logger.info(
                f"Image processed: {original_size / 1024:.1f}KB -> "
                f"{processed_size / 1024:.1f}KB (ratio: {compression_ratio:.2f})"
            )
            
            return processed_content
            
        except Exception as e:
            logger.error(f"Error processing image: {str(e)}")
            # Return original content if processing fails
            return image_content
    
    def _get_file_extension(self, filename: str) -> str:
        """Get file extension in lowercase"""
        if not filename:
            return ""
        return os.path.splitext(filename.lower())[1]
    
    async def check_vision_capability(self) -> bool:
        """Check if vision model is available and working"""
        try:
            # Create a simple test image (1x1 pixel)
            test_image = Image.new('RGB', (1, 1), color='red')
            img_buffer = io.BytesIO()
            test_image.save(img_buffer, format='JPEG')
            img_buffer.seek(0)
            
            # Encode to base64
            base64_image = base64.b64encode(img_buffer.getvalue()).decode('utf-8')
            
            # Test vision API
            response = await self.client.chat.completions.create(
                model=self.vision_model,
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "text",
                                "text": "What color is this image?"
                            },
                            {
                                "type": "image_url",
                                "image_url": {
                                    "url": f"data:image/jpeg;base64,{base64_image}"
                                }
                            }
                        ]
                    }
                ],
                max_tokens=50
            )
            
            return True
            
        except Exception as e:
            logger.error(f"Vision capability check failed: {str(e)}")
            return False
    
    def get_supported_formats(self) -> list:
        """Get list of supported image formats"""
        return list(self.supported_formats)
    
    async def extract_text_from_image(self, file: UploadFile) -> str:
        """
        Extract text from image using OCR capabilities
        
        Args:
            file: Uploaded image file
            
        Returns:
            Extracted text from the image
        """
        try:
            prompt = """Please extract all text visible in this image. 
            Return only the text content, maintaining the original formatting and structure as much as possible.
            If no text is visible, respond with 'No text found in image'."""
            
            return await self.analyze_image(file, prompt)
            
        except Exception as e:
            logger.error(f"Error extracting text from image: {str(e)}")
            raise Exception(f"Text extraction failed: {str(e)}")
