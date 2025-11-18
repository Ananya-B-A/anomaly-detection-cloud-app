import time
import requests
import random

URL = "http://localhost:8000/predict"

# normal-ish values matching sample_data.csv columns [temp, vib, load]
normal = [25.0, 0.02, 0.34]

def jitter(base):
    return [round(base[0] + random.uniform(-0.5,0.5), 2),
            round(base[1] + random.uniform(-0.01,0.01), 3),
            round(base[2] + random.uniform(-0.02,0.02), 2)]

def send(instance):
    r = requests.post(URL, json={"instance": instance})
    print("sent:", instance, "=>", r.json())

if __name__ == "__main__":
    # warmup: send some normals
    for _ in range(5):
        inst = jitter(normal)
        send(inst)
        time.sleep(0.5)
    # send some anomalies
    anomalies = [
        [90.0, 0.5, 0.99],     # big temp spike
        [10.0, 0.8, 0.05],     # low temp weird
        [25.0, 5.0, 0.34],     # huge vibration
    ]
    for a in anomalies:
        send(a)
        time.sleep(0.8)
