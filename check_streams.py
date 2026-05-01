import urllib.request
import json
import time

print("Checking input/output streams for Biosafety System...")

# Check backend status
try:
    print("\n1. Checking Latest Status Stream...")
    req = urllib.request.urlopen("http://localhost:8000/latest-status")
    status = json.loads(req.read().decode())
    print(f"Status Data Received: {json.dumps(status, indent=2)}")
except Exception as e:
    print(f"Failed to get status: {e}")

# Check recommendations stream
try:
    print("\n2. Checking AI Recommendations Stream...")
    req = urllib.request.urlopen("http://localhost:8000/recommendations")
    recs = json.loads(req.read().decode())
    print(f"Recommendations Data Received: {json.dumps(recs, indent=2)}")
except Exception as e:
    print(f"Failed to get recommendations: {e}")

# Check alerts stream
try:
    print("\n3. Checking Alerts Stream...")
    req = urllib.request.urlopen("http://localhost:8000/alerts")
    alerts = json.loads(req.read().decode())
    print(f"Alerts Data Received: {len(alerts)} alerts found.")
    for alert in alerts[:3]: # print top 3
        print(f" - {alert['timestamp']}: {alert['message']} (Severity: {alert['severity']})")
except Exception as e:
    print(f"Failed to get alerts: {e}")

print("\nStream check complete.")
