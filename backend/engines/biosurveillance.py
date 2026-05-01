class Biosurveillance:
    def __init__(self):
        self.consecutive_high_hazards = 0
        self.THRESHOLD = 3 # Triggers outbreak simulation after 3 consecutive high hazards

    def evaluate_spread_risk(self, severity: str) -> dict:
        if severity == "High":
            self.consecutive_high_hazards += 1
        else:
            self.consecutive_high_hazards = 0 # Reset if conditions normalize
            
        is_simulating = self.consecutive_high_hazards >= self.THRESHOLD
        
        return {
            "simulation_active": is_simulating,
            "spread_risk_percentage": min(self.consecutive_high_hazards * 15, 99) if is_simulating else 0,
            "simulated_affected_zones": ["Lab 2", "Corridor B"] if is_simulating else [],
            "mock_central_sync_status": "Syncing Data..." if is_simulating else "Idle"
        }

biosurveillance = Biosurveillance()
