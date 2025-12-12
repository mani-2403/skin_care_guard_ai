// File upload handling
const fileInput = document.getElementById('image');
const fileName = document.getElementById('fileName');
const imagePreview = document.getElementById('imagePreview');
const browseBtn = document.querySelector('.browse-btn');

browseBtn.addEventListener('click', () => {
    fileInput.click();
});

fileInput.addEventListener('change', (e) => {
    const file = e.target.files[0];
    if (file) {
        fileName.textContent = file.name;
        
        // Show image preview
        const reader = new FileReader();
        reader.onload = (event) => {
            imagePreview.innerHTML = `<img src="${event.target.result}" alt="Preview">`;
        };
        reader.readAsDataURL(file);
    } else {
        fileName.textContent = 'No file chosen';
        imagePreview.innerHTML = '';
    }
});

// Form submission
const form = document.getElementById('patientForm');
const analyzeBtn = document.getElementById('analyzeBtn');
const resultCard = document.getElementById('resultCard');
const loadingSpinner = document.getElementById('loadingSpinner');

form.addEventListener('submit', async (e) => {
    e.preventDefault();
    
    const formData = new FormData(form);
    const imageFile = formData.get('image');
    
    if (!imageFile || imageFile.size === 0) {
        alert('Please upload an image file.');
        return;
    }
    
    // Show loading spinner
    loadingSpinner.classList.remove('hidden');
    resultCard.classList.add('hidden');
    analyzeBtn.disabled = true;
    analyzeBtn.innerHTML = '<span>Analyzing...</span>';
    
    try {
        // Create FormData with only the image file
        const uploadData = new FormData();
        uploadData.append('file', imageFile);
        
        // Send to backend
        const response = await fetch('http://localhost:5000/predict', {
            method: 'POST',
            body: uploadData
        });
        
        if (!response.ok) {
            throw new Error(`Server error: ${response.status}`);
        }
        
        const data = await response.json();
        
        // Display results
        displayResults(data);
        
    } catch (error) {
        console.error('Error:', error);
        alert('Error analyzing image. Please make sure the backend server is running and try again.');
    } finally {
        // Hide loading spinner
        loadingSpinner.classList.add('hidden');
        analyzeBtn.disabled = false;
        analyzeBtn.innerHTML = '<span>🔍 Analyze Skin Image</span>';
    }
});

function displayResults(data) {
    const resultText = document.getElementById('resultText');
    const resultBadge = document.getElementById('resultBadge');
    const confidenceText = document.getElementById('confidenceText');
    const progressFill = document.getElementById('progressFill');
    const tipsText = document.getElementById('tipsText');
    
    // Set result
    resultText.textContent = data.result;
    
    // Update badge styling
    resultBadge.className = 'result-badge ' + data.result;
    
    // Set confidence
    const confidence = (data.confidence * 100).toFixed(1);
    confidenceText.textContent = `${confidence}%`;
    progressFill.style.width = `${confidence}%`;
    progressFill.textContent = `${confidence}%`;
    
    // Set tips
    tipsText.textContent = data.tips;
    
    // Show result card
    resultCard.classList.remove('hidden');
    resultCard.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
}

