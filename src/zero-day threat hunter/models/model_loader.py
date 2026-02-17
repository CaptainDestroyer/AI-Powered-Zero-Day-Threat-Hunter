
import tensorflow as tf
import numpy as np
import joblib
import json

class ModelLoader:
    """Simple model loader for the frontend application."""

    def __init__(self, model_path, scaler_path, metadata_path):
        # Load model with custom objects
        self.model = tf.keras.models.load_model(
            model_path,
            custom_objects={
                'mse': tf.keras.losses.MeanSquaredError(),
                'mae': tf.keras.metrics.MeanAbsoluteError()
            }
        )

        # Load scaler
        self.scaler = joblib.load(scaler_path)

        # Load metadata
        with open(metadata_path, 'r') as f:
            self.metadata = json.load(f)

        self.threshold = self.metadata['threshold']
        self.feature_names = self.metadata['feature_names']

        print(f"Model loaded successfully!")
        print(f"Input dimension: {self.metadata['input_dim']}")
        print(f"Anomaly threshold: {self.threshold:.6f}")

    def detect_anomaly(self, data):
        """Detect anomalies in new data."""

        # Ensure data is numpy array
        if not isinstance(data, np.ndarray):
            data = np.array(data)

        # Handle single sample
        if data.ndim == 1:
            data = data.reshape(1, -1)

        # Normalize data
        X_scaled = self.scaler.transform(data)

        # Get reconstructions
        reconstructions = self.model.predict(X_scaled, verbose=0)

        # Calculate reconstruction errors
        reconstruction_errors = np.mean(np.square(X_scaled - reconstructions), axis=1)

        # Determine anomalies
        is_anomaly = reconstruction_errors > self.threshold
        anomaly_scores = reconstruction_errors / self.threshold

        return {
            'is_anomaly': is_anomaly.tolist(),
            'anomaly_scores': anomaly_scores.tolist(),
            'reconstruction_errors': reconstruction_errors.tolist(),
            'threshold': self.threshold
        }

    def get_feature_importance(self, data):
        """Get feature importance for anomaly detection."""

        # Normalize data
        X_scaled = self.scaler.transform(data.reshape(1, -1))

        # Get reconstruction
        reconstruction = self.model.predict(X_scaled, verbose=0)

        # Calculate per-feature reconstruction error
        feature_errors = np.abs(X_scaled - reconstruction).flatten()

        # Normalize to importance scores
        importance_scores = feature_errors / np.sum(feature_errors)

        return {
            'feature_names': self.feature_names,
            'importance_scores': importance_scores.tolist(),
            'feature_errors': feature_errors.tolist()
        }

# Example usage:
# loader = ModelLoader('zero_day_autoencoder.h5',
#                     'zero_day_autoencoder_scaler.pkl',
#                     'zero_day_autoencoder_metadata.json')
# result = loader.detect_anomaly(sample_data)
