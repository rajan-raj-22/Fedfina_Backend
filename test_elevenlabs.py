import requests

HEADERS = {"xi-api-key": "sk_f4a998269f5de814ab855d17954c65669e51ced6520533bd"}

url1 = "https://api.elevenlabs.io/v1/convai/twilio/outbound-call"
r1 = requests.post(url1, headers=HEADERS, json={})
print(f"{url1}: {r1.status_code} {r1.text}")

url2 = "https://api.elevenlabs.io/v1/convai/phone/create-outbound-call"
r2 = requests.post(url2, headers=HEADERS, json={})
print(f"{url2}: {r2.status_code} {r2.text}")
