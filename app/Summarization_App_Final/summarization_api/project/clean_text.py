# clean_text.py
import re
import requests

def clean_text(text):
    """Remove control characters and other non-printable characters"""
    # Remove control characters (ASCII 0-31 except tab, newline, carriage return)
    text = re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]', '', text)
    # Replace multiple spaces with single space
    text = re.sub(r'\s+', ' ', text)
    return text.strip()

def test_summarize():
    url = "http://localhost:8001/summarize"
    
    # Your original text with potential control characters
    text = """
    Quantum computing represents a paradigm shift in computational technology. 
    Unlike classical bits that exist in states of 0 or 1, quantum bits or qubits 
    can exist in superpositions of both states simultaneously.
    """
    
    # Clean the text
    cleaned_text = clean_text(text)
    print(f"Cleaned text: {cleaned_text}")
    
    payload = {
        "text": cleaned_text,
        "max_length": 150,
        "min_length": 30
    }
    
    try:
        response = requests.post(url, json=payload)
        print(f"Status Code: {response.status_code}")
        print(f"Response: {response.json()}")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    test_summarize()