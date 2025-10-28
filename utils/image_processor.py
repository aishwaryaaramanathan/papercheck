import cv2
import numpy as np
from PIL import Image
import os
import logging

logger = logging.getLogger(__name__)

class ImageProcessor:
    """Utility class for image processing operations"""
    
    @staticmethod
    def resize_image(image_path, max_width=1024, max_height=1024):
        """Resize image while maintaining aspect ratio"""
        try:
            image = cv2.imread(image_path)
            height, width = image.shape[:2]
            
            # Calculate scaling factor
            scale = min(max_width/width, max_height/height, 1.0)
            
            if scale < 1.0:
                new_width = int(width * scale)
                new_height = int(height * scale)
                resized = cv2.resize(image, (new_width, new_height), interpolation=cv2.INTER_AREA)
                
                # Save resized image
                output_path = image_path.replace('.jpg', '_resized.jpg')
                cv2.imwrite(output_path, resized)
                return output_path
            
            return image_path
            
        except Exception as e:
            logger.error(f"Error resizing image: {str(e)}")
            return image_path
    
    @staticmethod
    def enhance_image_quality(image_path):
        """Enhance image quality for better OCR results"""
        try:
            image = cv2.imread(image_path)
            
            # Convert to grayscale
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            
            # Apply CLAHE (Contrast Limited Adaptive Histogram Equalization)
            clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8,8))
            enhanced = clahe.apply(gray)
            
            # Denoise
            denoised = cv2.fastNlMeansDenoising(enhanced)
            
            # Convert back to BGR
            result = cv2.cvtColor(denoised, cv2.COLOR_GRAY2BGR)
            
            # Save enhanced image
            output_path = image_path.replace('.jpg', '_enhanced.jpg')
            cv2.imwrite(output_path, result)
            
            return output_path
            
        except Exception as e:
            logger.error(f"Error enhancing image: {str(e)}")
            return image_path
    
    @staticmethod
    def validate_image(image_path):
        """Validate if the image is readable and has appropriate dimensions"""
        try:
            image = cv2.imread(image_path)
            if image is None:
                return False, "Could not read image file"
            
            height, width = image.shape[:2]
            
            # Check minimum dimensions
            if width < 100 or height < 100:
                return False, "Image dimensions too small"
            
            # Check maximum dimensions
            if width > 5000 or height > 5000:
                return False, "Image dimensions too large"
            
            return True, "Image is valid"
            
        except Exception as e:
            return False, f"Image validation error: {str(e)}"
    
    @staticmethod
    def create_thumbnail(image_path, size=(200, 200)):
        """Create a thumbnail of the image"""
        try:
            image = Image.open(image_path)
            image.thumbnail(size, Image.Resampling.LANCZOS)
            
            thumbnail_path = image_path.replace('.jpg', '_thumb.jpg')
            image.save(thumbnail_path, 'JPEG')
            
            return thumbnail_path
            
        except Exception as e:
            logger.error(f"Error creating thumbnail: {str(e)}")
            return None