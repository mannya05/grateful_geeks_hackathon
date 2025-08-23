import pickle
import numpy as np
from typing import Optional, Tuple
import time
import logging
import re

logger = logging.getLogger(__name__)

def clean_text(text: str) -> str:
    """
    Remove control characters and other non-printable characters from text
    to prevent JSON parsing errors
    """
    if not text:
        return ""
    
    # Remove control characters (ASCII 0-31 except tab, newline, carriage return)
    text = re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]', '', text)
    
    # Replace multiple spaces with single space
    text = re.sub(r'\s+', ' ', text)
    
    # Remove any other non-printable characters
    text = re.sub(r'[^\x20-\x7E\x0A\x0D\x09]', '', text)
    
    return text.strip()

def direct_summarize(text: str, max_length: int = 150, min_length: int = 30) -> Tuple[str, float]:
    """
    Direct summarization function that doesn't rely on pickle files
    """
    start_time = time.time()
    
    try:
        if not text or len(text.strip()) == 0:
            return "Input text is empty", 0.0
        
        # Clean the text first to remove any problematic characters
        text = clean_text(text.strip())
        
        # Choose summarization method based on text complexity
        if len(text) > 500:  # Long text - use extractive summarization
            summary = _extractive_summarize(text, max_length)
        else:  # Short text - use abstractive approach
            summary = _abstractive_summarize(text, max_length)
        
        processing_time = time.time() - start_time
        return summary, processing_time
        
    except Exception as e:
        logger.error(f"Summarization error: {str(e)}")
        return f"Error: {str(e)}", 0.0

def _extractive_summarize(text: str, max_length: int) -> str:
    """Extractive summarization - select important sentences"""
    try:
        # Split into sentences
        sentences = [s.strip() for s in text.split('.') if s.strip()]
        
        if len(sentences) <= 1:
            return _abstractive_summarize(text, max_length)
        
        # Simple heuristic: first sentences are often important
        important_sentences = sentences[:2]  # Take first 2 sentences
        
        # Also include sentences with keywords (simple version)
        keywords = ['important', 'key', 'summary', 'conclusion', 'result', 'therefore', 'thus']
        for sentence in sentences[2:]:
            if any(keyword in sentence.lower() for keyword in keywords):
                important_sentences.append(sentence)
                if len(important_sentences) >= 3:  # Limit to 3 sentences
                    break
        
        summary = '. '.join(important_sentences) + '.'
        
        # Trim if too long
        if len(summary) > max_length:
            words = summary.split()
            summary = ' '.join(words[:max_length//5]) + '...'
            
        return summary
        
    except Exception as e:
        return _abstractive_summarize(text, max_length)

def _abstractive_summarize(text: str, max_length: int) -> str:
    """Abstractive summarization - generate new summary"""
    try:
        words = text.split()
        
        if len(words) <= max_length//5:
            return text  # Already short enough
        
        # Simple rule-based abstractive summarization
        if '.' in text:
            # For text with sentences, take first and last parts
            sentences = [s.strip() for s in text.split('.') if s.strip()]
            if len(sentences) >= 2:
                summary = sentences[0] + '. ' + sentences[-1] + '.'
            else:
                summary = sentences[0] + '.'
        else:
            # For continuous text, take beginning and end
            quarter_length = len(text) // 4
            summary = text[:quarter_length] + '... ' + text[-quarter_length:]
        
        # Ensure summary length is appropriate
        if len(summary) > max_length:
            words = summary.split()
            summary = ' '.join(words[:max_length//5]) + '...'
            
        return summary
        
    except Exception as e:
        # Fallback: simple truncation
        return text[:max_length] + ('...' if len(text) > max_length else '')

class SummarizationModel:
    def __init__(self, model_path: str):
        self.model = None
        self.tokenizer = None
        self.model_path = model_path
        self.is_loaded = False
        
    def load_model(self):
        """Load the model from pickle file - but use direct summarization as fallback"""
        try:
            with open(self.model_path, 'rb') as f:
                loaded_data = pickle.load(f)
            
            logger.info(f"Loaded data type: {type(loaded_data)}")
            
            if isinstance(loaded_data, dict):
                self.model = loaded_data.get('model')
                self.tokenizer = loaded_data.get('tokenizer')
                logger.info(f"Model: {type(self.model) if self.model else 'None'}")
                logger.info(f"Tokenizer: {type(self.tokenizer) if self.tokenizer else 'None'}")
                if isinstance(loaded_data, dict):
                    logger.info(f"Dict keys: {list(loaded_data.keys())}")
            else:
                self.model = loaded_data
                logger.info(f"Model: {type(self.model)}")
                
            self.is_loaded = True
            logger.info("Model loaded successfully")
            
        except Exception as e:
            logger.error(f"Error loading model: {str(e)}")
            # Even if loading fails, we can still use direct summarization
            self.is_loaded = True
            logger.info("Using direct summarization as fallback")
    
    def preprocess_text(self, text: str) -> str:
        """Preprocess input text"""
        return clean_text(text.strip())
    
    def safe_summarize(self, text, max_length=150, min_length=30, do_sample=False):
        """
        Safe wrapper for summarization to handle various edge cases
        """
        try:
            if not text or len(text.strip()) == 0:
                return "Input text is empty"
            
            # Clean the text first
            text = clean_text(text.strip())
            
            # Use direct summarization instead of relying on pickle model
            summary, _ = direct_summarize(text, max_length, min_length)
            return summary
            
        except Exception as e:
            return f"Error in summarization: {str(e)}"

    def summarize(self, text: str, max_length: int = 150, min_length: int = 30):
        """Generate summary for given text using direct summarization"""
        if not self.is_loaded:
            self.load_model()  # Try to load model, but will use direct summarization anyway
        
        start_time = time.time()
        
        try:
            processed_text = self.preprocess_text(text)
            summary, processing_time = direct_summarize(processed_text, max_length, min_length)
            return summary, processing_time
            
        except Exception as e:
            logger.error(f"Error during summarization: {str(e)}")
            # Fallback to simple summarization
            words = text.split()
            simple_summary = " ".join(words[:min(len(words), 50)])
            return simple_summary, 0.1

# Quick test
if __name__ == "__main__":
    # Test with text containing special characters
    test_text = """
    Quantum computing represents a paradigm shift\u0003 in computational technology. 
    Unlike classical bits that exist in states of 0 or 1, quantum bits or qubits 
    can exist in superpositions of both states simultaneously\u0007.
    """
    
    print("Testing with special characters:")
    summary, time_taken = direct_summarize(test_text)
    print(f"Summary: {summary}")
    print(f"Time: {time_taken:.4f}s")
    print(f"Original length: {len(test_text)}")
    print(f"Summary length: {len(summary)}")