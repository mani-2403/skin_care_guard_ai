from flask import Flask, request, jsonify
from flask_cors import CORS
import tensorflow as tf
import numpy as np
from PIL import Image
import io
import os

app = Flask(__name__)
CORS(app)  # Enable CORS for frontend requests

# Global variable to store the loaded model
model = None

def load_model():
    """Load the skin cancer detection model"""
    global model
    model_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'model', 'skin_model.h5')
    
    if not os.path.exists(model_path):
        raise FileNotFoundError(f"Model file not found at {model_path}. Please upload skin_model.h5 to the model folder.")
    
    try:
        model = tf.keras.models.load_model(model_path)
        print(f"Model loaded successfully from {model_path}")
        return model
    except Exception as e:
        raise Exception(f"Error loading model: {str(e)}")

def preprocess_image(image_file):
    """
    Preprocess the uploaded image for model prediction
    
    Args:
        image_file: File object from Flask request
        
    Returns:
        Preprocessed image array ready for model prediction
    """
    try:
        # Read image file
        image_bytes = image_file.read()
        image = Image.open(io.BytesIO(image_bytes))
        
        # Convert to RGB if necessary
        if image.mode != 'RGB':
            image = image.convert('RGB')
        
        # Resize to (224, 224) as required
        image = image.resize((224, 224))
        
        # Convert to numpy array
        img_array = np.array(image)
        
        # Normalize to 0-1 range
        img_array = img_array.astype('float32') / 255.0
        
        # Add batch dimension: (1, 224, 224, 3)
        img_array = np.expand_dims(img_array, axis=0)
        
        return img_array
    except Exception as e:
        raise Exception(f"Error preprocessing image: {str(e)}")

def predict_skin_condition(img_array):
    """
    Predict skin condition using the loaded model
    
    Args:
        img_array: Preprocessed image array
        
    Returns:
        Tuple of (prediction_class, confidence_score)
    """
    try:
        # Get model prediction
        predictions = model.predict(img_array, verbose=0)
        
        # Get the highest probability
        confidence = float(np.max(predictions))
        
        # Get predicted class index
        predicted_class_idx = int(np.argmax(predictions))
        
        # Map class index to label
        # Assuming model outputs: 0=normal, 1=benign, 2=malignant
        # Adjust these mappings based on your actual model's class indices
        class_mapping = {
            0: 'normal',
            1: 'benign',
            2: 'malignant'
        }
        
        # If model has different number of classes, handle accordingly
        if len(predictions[0]) == 2:
            # Binary classification: 0=normal, 1=malignant
            class_mapping = {0: 'normal', 1: 'malignant'}
        elif len(predictions[0]) == 3:
            # Three classes: 0=normal, 1=benign, 2=malignant
            class_mapping = {0: 'normal', 1: 'benign', 2: 'malignant'}
        else:
            # Default: use index as class name
            class_mapping = {i: f'class_{i}' for i in range(len(predictions[0]))}
            if predicted_class_idx == 0:
                predicted_class = 'normal'
            elif predicted_class_idx == len(predictions[0]) - 1:
                predicted_class = 'malignant'
            else:
                predicted_class = 'benign'
        
        predicted_class = class_mapping.get(predicted_class_idx, 'unknown')
        
        return predicted_class, confidence
    except Exception as e:
        raise Exception(f"Error during prediction: {str(e)}")

def get_prevention_tips(result):
    """
    Get prevention tips based on prediction result
    
    Args:
        result: Prediction result ('malignant', 'benign', or 'normal')
        
    Returns:
        Prevention tips string
    """
    tips = {
        'malignant': "Immediate medical consultation required. Avoid sun exposure and schedule biopsy.",
        'benign': "Low risk but monitor regularly. Use sunscreen SPF 30+. Avoid scratching.",
        'normal': "Skin is normal. Maintain hygiene, drink water, avoid harsh chemicals."
    }
    
    return tips.get(result, "Please consult with a dermatologist for professional advice.")

@app.route('/predict', methods=['POST'])
def predict():
    """
    Main prediction endpoint
    
    Accepts POST request with image file in 'file' field
    Returns JSON response with result, confidence, and tips
    """
    try:
        # Check if file is present
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        file = request.files['file']
        
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        # Check if model is loaded
        if model is None:
            return jsonify({'error': 'Model not loaded. Please check server logs.'}), 500
        
        # Preprocess image
        img_array = preprocess_image(file)
        
        # Get prediction
        result, confidence = predict_skin_condition(img_array)
        
        # Get prevention tips
        tips = get_prevention_tips(result)
        
        # Return JSON response
        response = {
            'result': result,
            'confidence': confidence,
            'tips': tips
        }
        
        return jsonify(response), 200
        
    except FileNotFoundError as e:
        return jsonify({'error': str(e)}), 404
    except Exception as e:
        return jsonify({'error': f'Prediction error: {str(e)}'}), 500

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'model_loaded': model is not None
    }), 200

if __name__ == '__main__':
    # Load model on startup
    try:
        load_model()
    except Exception as e:
        print(f"Warning: Could not load model on startup: {str(e)}")
        print("Model will need to be loaded before making predictions.")
    
    # Run Flask app
    app.run(debug=True, host='0.0.0.0', port=5000)

