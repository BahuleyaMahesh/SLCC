class HazardDetector:
    def __init__(self):
        # Thresholds
        self.TEMP_HIGH = 28.0
        self.TEMP_CRITICAL = 32.0
        
        self.GAS_HIGH = 400
        self.GAS_CRITICAL = 700
        
        self.PM25_HIGH = 50
        self.PM25_CRITICAL = 150

    def detect(self, temp: float, hum: float, gas: int, pm25: int):
        hazard_type = "None"
        severity = "Low"
        
        hazards = []
        
        if gas >= self.GAS_CRITICAL:
            hazards.append("Critical Gas Leak")
            severity = "High"
        elif gas >= self.GAS_HIGH:
            hazards.append("Elevated Gas Levels")
            severity = max(severity, "Medium")
            
        if pm25 >= self.PM25_CRITICAL:
            hazards.append("Severe Particulate Contamination")
            severity = "High"
        elif pm25 >= self.PM25_HIGH:
            hazards.append("Poor Air Quality")
            if severity != "High": severity = "Medium"
            
        if temp >= self.TEMP_CRITICAL:
            hazards.append("Critical Thermal Anomaly")
            severity = "High"
        elif temp >= self.TEMP_HIGH:
            hazards.append("High Temperature")
            if severity != "High": severity = "Medium"
            
        if not hazards:
            return "None", "Low"
            
        return " | ".join(hazards), severity

hazard_detector = HazardDetector()
