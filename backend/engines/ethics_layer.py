import json

class EthicsLayer:
    def strip_pii(self, data: dict) -> dict:
        """
        Ensure no personal identifiers are present in the sensor payload.
        (Although sensor data usually lacks PII, this is a required fail-safe).
        """
        safe_keys = ["temperature", "humidity", "gas_level", "pm2_5"]
        clean_data = {k: v for k, v in data.items() if k in safe_keys}
        return clean_data

    def calculate_ethical_risk_score(self, confidence: float, hazard_severity: str) -> float:
        """
        Ethical Risk Score combines prediction confidence and hazard severity.
        Lower confidence on high severity events = High Ethical Risk (needs human review).
        """
        base_risk = 0.0
        if hazard_severity == "High":
            base_risk = 0.8
        elif hazard_severity == "Medium":
            base_risk = 0.5
        else:
            base_risk = 0.1
            
        # If the model is not confident, the ethical risk of acting automatically is higher
        uncertainty = 1.0 - confidence
        
        # Weighted combination
        ethical_risk = (base_risk * 0.6) + (uncertainty * 0.4)
        return min(round(ethical_risk, 2), 1.0)

    def generate_transparency_rationale(self, bsl_level: int, hazard_type: str, temp: float, gas: int, pm25: int) -> str:
        rationale = f"Assigned BSL-{bsl_level} due to: "
        reasons = []
        if gas > 400: reasons.append(f"Elevated gas levels ({gas})")
        if temp > 28: reasons.append(f"High temperature ({temp}C)")
        if pm25 > 50: reasons.append(f"Poor air quality PM2.5 ({pm25})")
        
        if not reasons:
            return "All parameters within normal operating baselines."
        
        return rationale + ", ".join(reasons) + f". Resulting hazard classification: {hazard_type}."

ethics_layer = EthicsLayer()
