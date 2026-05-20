import requests
import json

url = "http://127.0.0.1:8000/score-log"

# Test 1: Normal Log
normal_payload = {"message": "PacketResponder 1 for block blk_38865049064139660 terminating"}
print("Sending normal log payload...")
response = requests.post(url, json=normal_payload)
print("Normal Log Response:")
print(json.dumps(response.json(), indent=2))

# Test 2: Anomalous Log
anomaly_payload = {"message": "BLOCK* NameSystem.allocateBlock: /user/root/rand/_temporary/_task_200811092030_0001_m_000590_0/part-00590. blk_-1727475099218615100"}
print("\nSending anomalous log payload...")
response = requests.post(url, json=anomaly_payload)
print("Anomalous Log Response:")
print(json.dumps(response.json(), indent=2))
