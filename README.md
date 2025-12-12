# Model Directory

## Instructions

1. Place your trained model file here with the exact filename: **`skin_model.h5`**

2. The backend will automatically load the model from this location when you start the Flask server.

3. Expected file path: `skinguard-ai/model/skin_model.h5`

## Model Requirements

- File format: `.h5` (Keras/TensorFlow HDF5 format)
- Input shape: The backend preprocesses images to (224, 224, 3)
- Output: The model should output predictions for skin conditions
  - Expected classes: `normal`, `benign`, `malignant`
  - Or binary: `normal`, `malignant`
  - The backend will automatically map the output indices

## Verification

After placing the model file, you can verify it's loaded correctly by:
1. Starting the backend server: `python backend/app.py`
2. Checking the console output for "Model loaded successfully"
3. Or visiting: `http://localhost:5000/health` to check model status

