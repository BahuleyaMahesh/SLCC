import numpy as np
from sklearn.ensemble import RandomForestClassifier

class BSLClassifier:
    def __init__(self):
        # We simulate a trained Random Forest for immediate usability without requiring
        # the user to train a model first. In a real system, we would load a .pkl model.
        self.model = RandomForestClassifier(n_estimators=10, random_state=42)
        
        # Dummy training data to initialize the model weights
        # Features: [temperature, humidity, gas_level, pm2_5]
        X_dummy = np.array([
            [22.0, 45.0, 100, 20],   # Normal -> BSL-1
            [26.0, 55.0, 300, 50],   # Elevated -> BSL-2
            [30.0, 70.0, 800, 150],  # Critical -> BSL-3
            [20.0, 40.0, 50, 10],    # Normal -> BSL-1
            [35.0, 80.0, 1000, 300]  # Severe -> BSL-3
        ])
        y_dummy = np.array([1, 2, 3, 1, 3])
        self.model.fit(X_dummy, y_dummy)

    def classify(self, temp: float, hum: float, gas: int, pm25: int):
        """
        Hybrid Approach: Rules + ML
        """
        features = np.array([[temp, hum, gas, pm25]])
        
        # 1. Rule-based fast overrides (Safety First)
        if temp > 32 or gas > 700 or pm25 > 200:
            return 3, 0.95 # BSL-3 with high confidence due to critical threshold
            
        # 2. ML Prediction
        prediction = self.model.predict(features)[0]
        probabilities = self.model.predict_proba(features)[0]
        confidence = float(np.max(probabilities))
        
        return int(prediction), confidence

bsl_classifier = BSLClassifier()
