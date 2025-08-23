# test_api.py
import requests
import json

def test_summarize():
    url = "http://localhost:8001/summarize"
    
    # Your text to summarize
    text = """
    Quantum computing represents a paradigm shift in computational technology, 
    leveraging the principles of quantum mechanics to process information in ways 
    fundamentally different from classical computers. Unlike classical bits that 
    exist in states of 0 or 1, quantum bits or qubits can exist in superpositions 
    of both states simultaneously, enabling parallel computation on an unprecedented scale.
    """
    
    payload = {
        "text": text,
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