import os
import tempfile
from typing import List
from fastapi import UploadFile
import PyPDF2
import docx
from loguru import logger
import aiofiles

class FileService:
    """Service for processing and chunking documents"""
    
    def __init__(self):
        """Initialize file service with default configuration"""
        self.chunk_size = int(os.getenv("CHUNK_SIZE", 1000))
        self.chunk_overlap = int(os.getenv("CHUNK_OVERLAP", 100))
        self.supported_extensions = {'.pdf', '.txt', '.docx'}
    
    async def process_file(self, file: UploadFile) -> List[str]:
        """
        Process uploaded file and return text chunks
        
        Args:
            file: FastAPI UploadFile object
            
        Returns:
            List of text chunks
        """
        try:
            # Validate file type
            file_extension = self._get_file_extension(file.filename)
            if file_extension not in self.supported_extensions:
                raise ValueError(f"Unsupported file type: {file_extension}")
            
            # Read file content
            content = await file.read()
            
            # Extract text based on file type
            if file_extension == '.pdf':
                text = await self._extract_pdf_text(content)
            elif file_extension == '.txt':
                text = await self._extract_txt_text(content)
            elif file_extension == '.docx':
                text = await self._extract_docx_text(content)
            else:
                raise ValueError(f"Unsupported file type: {file_extension}")
            
            # Clean and chunk text
            cleaned_text = self._clean_text(text)
            chunks = self._chunk_text(cleaned_text)
            
            logger.info(f"Processed {file.filename}: {len(text)} chars -> {len(chunks)} chunks")
            return chunks
            
        except Exception as e:
            logger.error(f"Error processing file {file.filename}: {str(e)}")
            raise Exception(f"File processing failed: {str(e)}")
    
    async def _extract_pdf_text(self, content: bytes) -> str:
        """Extract text from PDF content"""
        try:
            # Save content to temporary file
            with tempfile.NamedTemporaryFile(suffix='.pdf', delete=False) as tmp_file:
                tmp_file.write(content)
                tmp_file_path = tmp_file.name
            
            # Extract text using PyPDF2
            text = ""
            with open(tmp_file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                for page_num, page in enumerate(pdf_reader.pages):
                    page_text = page.extract_text()
                    if page_text.strip():
                        text += f"\n--- Page {page_num + 1} ---\n{page_text}\n"
            
            # Clean up temporary file
            os.unlink(tmp_file_path)
            
            return text
            
        except Exception as e:
            logger.error(f"Error extracting PDF text: {str(e)}")
            raise Exception(f"PDF text extraction failed: {str(e)}")
    
    async def _extract_txt_text(self, content: bytes) -> str:
        """Extract text from TXT content"""
        try:
            # Try different encodings
            encodings = ['utf-8', 'latin-1', 'ascii', 'utf-16']
            
            for encoding in encodings:
                try:
                    return content.decode(encoding)
                except UnicodeDecodeError:
                    continue
            
            # If all encodings fail, use utf-8 with error handling
            return content.decode('utf-8', errors='replace')
            
        except Exception as e:
            logger.error(f"Error extracting TXT text: {str(e)}")
            raise Exception(f"TXT text extraction failed: {str(e)}")
    
    async def _extract_docx_text(self, content: bytes) -> str:
        """Extract text from DOCX content"""
        try:
            # Save content to temporary file
            with tempfile.NamedTemporaryFile(suffix='.docx', delete=False) as tmp_file:
                tmp_file.write(content)
                tmp_file_path = tmp_file.name
            
            # Extract text using python-docx
            doc = docx.Document(tmp_file_path)
            text = ""
            
            for paragraph in doc.paragraphs:
                if paragraph.text.strip():
                    text += paragraph.text + "\n"
            
            # Extract text from tables
            for table in doc.tables:
                for row in table.rows:
                    for cell in row.cells:
                        if cell.text.strip():
                            text += cell.text + " "
                    text += "\n"
            
            # Clean up temporary file
            os.unlink(tmp_file_path)
            
            return text
            
        except Exception as e:
            logger.error(f"Error extracting DOCX text: {str(e)}")
            raise Exception(f"DOCX text extraction failed: {str(e)}")
    
    def _clean_text(self, text: str) -> str:
        """Clean and normalize text"""
        # Remove excessive whitespace
        lines = text.split('\n')
        cleaned_lines = []
        
        for line in lines:
            # Strip whitespace and skip empty lines
            cleaned_line = line.strip()
            if cleaned_line:
                cleaned_lines.append(cleaned_line)
        
        # Join lines and normalize spaces
        cleaned_text = ' '.join(cleaned_lines)
        
        # Remove multiple spaces
        import re
        cleaned_text = re.sub(r'\s+', ' ', cleaned_text)
        
        return cleaned_text.strip()
    
    def _chunk_text(self, text: str) -> List[str]:
        """Split text into overlapping chunks"""
        if not text:
            return []
        
        chunks = []
        start = 0
        
        while start < len(text):
            # Calculate end position
            end = start + self.chunk_size
            
            # If this isn't the last chunk, try to break at word boundary
            if end < len(text):
                # Find the last space within the chunk size
                last_space = text.rfind(' ', start, end)
                if last_space > start:
                    end = last_space
            
            # Extract chunk
            chunk = text[start:end].strip()
            if chunk:
                chunks.append(chunk)
            
            # Move start position (with overlap)
            if end >= len(text):
                break
            start = end - self.chunk_overlap
            
            # Ensure we make progress
            if start <= chunks[-1] if chunks else 0:
                start = end
        
        return chunks
    
    def _get_file_extension(self, filename: str) -> str:
        """Get file extension in lowercase"""
        if not filename:
            return ""
        return os.path.splitext(filename.lower())[1]
    
    def get_supported_formats(self) -> List[str]:
        """Get list of supported file formats"""
        return list(self.supported_extensions)
    
    async def validate_file(self, file: UploadFile) -> bool:
        """Validate if file can be processed"""
        try:
            # Check file extension
            extension = self._get_file_extension(file.filename)
            if extension not in self.supported_extensions:
                return False
            
            # Check file size (max 50MB)
            file.file.seek(0, 2)  # Seek to end
            size = file.file.tell()
            file.file.seek(0)  # Reset to beginning
            
            max_size = 50 * 1024 * 1024  # 50MB
            if size > max_size:
                return False
            
            return True
            
        except Exception as e:
            logger.error(f"Error validating file: {str(e)}")
            return False
