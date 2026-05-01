import requests
import time
import random

URL = "http://localhost:8000/sensor-data"

print("Starting Biosafety Sensor Simulator...")
print("This will send mock data to the backend every 5 seconds.")
print("Press Ctrl+C to stop.\n")

def simulate():
    # Start with normal baseline (BSL-1)
    temp = 22.0
    hum = 45.0
    gas = 150
    pm25 = 20

    cycle = 0

    while True:
        cycle += 1
        
        # Introduce a hazard around cycle 5
        if cycle >= 5 and cycle < 10:
            print(">> SIMULATING GAS LEAK HAZARD <<")
            gas = random.randint(450, 600)  # Elevated
            temp += 1.5
        elif cycle >= 10 and cycle < 15:
            print(">> SIMULATING CRITICAL BSL-3 EVENT <<")
            gas = random.randint(750, 900)  # Critical
            pm25 = random.randint(160, 200) # Critical
            temp = random.randint(33, 36)   # Critical
        else:
            # Normal drift
            temp = max(20.0, min(26.0, temp + random.uniform(-0.5, 0.5)))
            hum = max(30.0, min(60.0, hum + random.uniform(-2.0, 2.0)))
            gas = max(100, min(200, gas + random.randint(-10, 10)))
            pm25 = max(10, min(30, pm25 + random.randint(-2, 2)))

        payload = {
            "temperature": round(temp, 2),
            "humidity": round(hum, 2),
            "gas_level": int(gas),
            "pm2_5": int(pm25)
        }

        try:
            response = requests.post(URL, json=payload)
            if response.status_code == 200:
                data = response.json()
                print(f"Sent: {payload} | BSL: {data['bsl_level']} | Hazard: {data['hazard_severity']}")
            else:
                print(f"Failed to send data: {response.status_code} {response.text}")
        except Exception as e:
            print(f"Connection error: Make sure FastAPI backend is running! ({e})")

        time.sleep(5)

if __name__ == "__main__":
    try:
        simulate()
    except KeyboardInterrupt:
        print("\nSimulator stopped.")
