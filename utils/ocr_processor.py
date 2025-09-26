import os
import tempfile
import logging
from PIL import Image
import fitz  # PyMuPDF
import io
import base64

# Try to import pytesseract, handle if not available
try:
    import pytesseract
    TESSERACT_AVAILABLE = True
except ImportError:
    TESSERACT_AVAILABLE = False
    print("Warning: pytesseract not available. OCR functionality will be limited.")

# Try to import pdf2image, handle if not available
try:
    from pdf2image import convert_from_path
    PDF2IMAGE_AVAILABLE = True
except ImportError:
    PDF2IMAGE_AVAILABLE = False
    print("Warning: pdf2image not available. Using PyMuPDF fallback for image extraction.")

class OCRProcessor:
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        # Configure Tesseract path if needed (uncomment and adjust for your system)
        # pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
    
    def extract_text_from_pdf(self, pdf_path):
        """Extract text from PDF using PyMuPDF (faster for text-based PDFs)"""
        try:
            doc = fitz.open(pdf_path)
            text_content = ""
            
            for page_num in range(len(doc)):
                page = doc.load_page(page_num)
                text = page.get_text()
                if text.strip():
                    text_content += f"--- Page {page_num + 1} ---\n"
                    text_content += text + "\n\n"
            
            doc.close()
            return text_content.strip()
        
        except Exception as e:
            self.logger.error(f"Error extracting text from PDF: {str(e)}")
            raise Exception(f"Failed to extract text from PDF: {str(e)}")
    
    def extract_images_from_pdf(self, pdf_path):
        """Extract images from PDF for OCR processing"""
        try:
            images = []
            doc = fitz.open(pdf_path)
            
            for page_num in range(len(doc)):
                page = doc.load_page(page_num)
                # Get page as image
                mat = fitz.Matrix(2.0, 2.0)  # Increase resolution for better OCR
                pix = page.get_pixmap(matrix=mat)
                img_data = pix.tobytes("png")
                
                # Convert to PIL Image
                img = Image.open(io.BytesIO(img_data))
                images.append({
                    'image': img,
                    'page': page_num + 1
                })
            
            doc.close()
            return images
        
        except Exception as e:
            self.logger.error(f"Error extracting images from PDF: {str(e)}")
            raise Exception(f"Failed to extract images from PDF: {str(e)}")
    
    def perform_ocr_on_images(self, image_list):
        """Perform OCR on a list of images"""
        try:
            if not TESSERACT_AVAILABLE:
                raise Exception("Tesseract OCR is not installed. Please install Tesseract OCR to use this feature.")
            
            ocr_text = ""
            
            for img_data in image_list:
                image = img_data['image']
                page_num = img_data['page']
                
                # Preprocess image for better OCR
                processed_image = self.preprocess_image(image)
                
                # Perform OCR
                text = pytesseract.image_to_string(processed_image, lang='eng')
                
                if text.strip():
                    ocr_text += f"--- Page {page_num} (OCR) ---\n"
                    ocr_text += text.strip() + "\n\n"
            
            return ocr_text.strip()
        
        except Exception as e:
            self.logger.error(f"Error performing OCR: {str(e)}")
            raise Exception(f"Failed to perform OCR: {str(e)}")
    
    def preprocess_image(self, image):
        """Preprocess image for better OCR results"""
        try:
            # Convert to grayscale
            if image.mode != 'L':
                image = image.convert('L')
            
            # Resize if too small (minimum 300 DPI equivalent)
            width, height = image.size
            if width < 1000 or height < 1000:
                scale_factor = max(1000 / width, 1000 / height)
                new_width = int(width * scale_factor)
                new_height = int(height * scale_factor)
                image = image.resize((new_width, new_height), Image.Resampling.LANCZOS)
            
            return image
        
        except Exception as e:
            self.logger.error(f"Error preprocessing image: {str(e)}")
            return image  # Return original if preprocessing fails
    
    def process_pdf_with_ocr(self, pdf_path):
        """Main function to process PDF with OCR"""
        try:
            # First, try to extract text directly (for text-based PDFs)
            direct_text = self.extract_text_from_pdf(pdf_path)
            
            # If we got substantial text, use it
            if len(direct_text.strip()) > 100:
                self.logger.info("PDF contains selectable text, using direct extraction")
                return direct_text
            
            # Check if OCR is available
            if not TESSERACT_AVAILABLE:
                if len(direct_text.strip()) > 0:
                    return direct_text + "\n\n[Note: OCR not available - only selectable text extracted]"
                else:
                    raise Exception("Tesseract OCR is not installed. Please install Tesseract OCR to extract text from scanned PDFs.")
            
            # Otherwise, use OCR on images
            self.logger.info("PDF appears to be scanned, using OCR")
            images = self.extract_images_from_pdf(pdf_path)
            ocr_text = self.perform_ocr_on_images(images)
            
            if not ocr_text.strip():
                raise Exception("No text could be extracted from the PDF")
            
            return ocr_text
        
        except Exception as e:
            self.logger.error(f"Error processing PDF with OCR: {str(e)}")
            raise Exception(f"Failed to process PDF with OCR: {str(e)}")
    
    def save_text_to_file(self, text_content, output_path):
        """Save extracted text to a file"""
        try:
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(text_content)
            return output_path
        except Exception as e:
            self.logger.error(f"Error saving text to file: {str(e)}")
            raise Exception(f"Failed to save text to file: {str(e)}")
