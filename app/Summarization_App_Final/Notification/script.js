// Initialize API URL from localStorage or use default
let API_URL = localStorage.getItem('apiUrl') || 'http://localhost:8001/summarize';
document.getElementById('current-api-url').textContent = API_URL;
document.getElementById('api-url-input').value = API_URL;

// Function to save API URL
function saveApiUrl() {
    const newUrl = document.getElementById('api-url-input').value.trim();
    if (newUrl) {
        API_URL = newUrl;
        localStorage.setItem('apiUrl', newUrl);
        document.getElementById('current-api-url').textContent = newUrl;
        showStatus('API URL saved successfully!', 'success');
    } else {
        showStatus('Please enter a valid URL', 'error');
    }
}

// Show status message
function showStatus(message, type = 'info') {
    const statusDiv = document.getElementById('connection-status');
    statusDiv.textContent = message;
    statusDiv.className = `status-message ${type}`;
    setTimeout(() => {
        statusDiv.textContent = '';
        statusDiv.className = 'status-message';
    }, 3000);
}

async function summarizeText() {
    const text = document.getElementById('medical-text').value.trim();
    const resultDiv = document.getElementById('summary-result');
    const button = document.querySelector('.summarize-btn');
    
    if (!text) {
        resultDiv.innerHTML = '<div class="error">Please enter some medical text to summarize</div>';
        return;
    }
    
    // Show loading state
    button.disabled = true;
    button.innerHTML = '<div class="loading"></div> Summarizing...';
    resultDiv.innerHTML = '<p class="loading-text">Analyzing medical text...</p>';
    
    try {
        const response = await fetch(API_URL, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                text: text,
                max_length: 150,
                min_length: 50
            })
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || `API error: ${response.status}`);
        }
        
        resultDiv.innerHTML = `
            <h4>Medical Summary:</h4>
            <p class="summary-text">${data.summary}</p>
            <div class="stats">
                Original: ${data.original_length} characters → 
                Summary: ${data.summary_length} characters
                ${data.processing_time ? ` (Processed in ${data.processing_time}s)` : ''}
            </div>
        `;
        
    } catch (error) {
        console.error('Summarization error:', error);
        resultDiv.innerHTML = `
            <div class="error">
                <h4>Connection Issue</h4>
                <p>Unable to connect to summarization service at ${API_URL}.</p>
                <p><strong>Basic Summary:</strong> ${fallbackSummarize(text)}</p>
                <p class="error-detail">Error: ${error.message}</p>
                <p><small>Make sure your FastAPI server is running: <code>python run.py</code></small></p>
            </div>
        `;
    } finally {
        // Reset button
        button.disabled = false;
        button.innerHTML = 'Summarize Medical Text';
    }
}

function fallbackSummarize(text) {
    // Simple fallback summarization for medical text
    if (!text) return '';
    
    const sentences = text.split('.').filter(s => s.trim().length > 0);
    
    if (sentences.length >= 2) {
        // For medical text, first and last sentences are often important
        return sentences[0].trim() + '. ' + sentences[sentences.length - 1].trim() + '.';
    } else if (sentences.length === 1) {
        // If only one sentence, take first 20 words
        const words = sentences[0].split(' ').slice(0, 20).join(' ');
        return words + (words.split(' ').length === 20 ? '...' : '');
    }
    
    return text.split(' ').slice(0, 30).join(' ') + '...';
}

// Test function to check API connection
async function testConnection() {
    const statusDiv = document.getElementById('connection-status');
    statusDiv.innerHTML = 'Testing connection...';
    statusDiv.className = 'status-message testing';
    
    try {
        const response = await fetch(API_URL.replace('/summarize', '/health'));
        
        if (response.ok) {
            const data = await response.json();
            statusDiv.innerHTML = `✅ Connected! Status: ${data.status}, Model: ${data.model_loaded ? 'Loaded' : 'Fallback'}`;
            statusDiv.className = 'status-message success';
        } else {
            throw new Error(`HTTP ${response.status}`);
        }
    } catch (error) {
        statusDiv.innerHTML = `❌ Connection failed: ${error.message}`;
        statusDiv.className = 'status-message error';
        
        // Try the raw endpoint as fallback
        try {
            const testResponse = await fetch(API_URL, {
                method: 'OPTIONS'
            });
            if (testResponse.ok) {
                statusDiv.innerHTML += ' (But API endpoint exists)';
            }
        } catch (e) {
            // Ignore secondary error
        }
    }
}

// Add some sample text on click for testing
document.getElementById('medical-text').addEventListener('click', function() {
    if (this.value === '') {
        this.value = `Patient presents with acute upper respiratory symptoms including cough, fever of 101.5°F, and nasal congestion. Physical examination reveals pharyngeal erythema and bilateral cervical lymphadenopathy. Rapid strep test negative. White blood cell count elevated at 14,000/μL. Diagnosis: viral pharyngitis. Recommended treatment: supportive care with acetaminophen for fever, increased fluid intake, and rest. Follow up in 48 hours if symptoms worsen or persist.`;
    }
});

// Test connection on page load
window.addEventListener('load', function() {
    setTimeout(testConnection, 1000);
});