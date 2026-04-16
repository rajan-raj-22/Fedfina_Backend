import time
from app.auth.service import hash_password, verify_password

start = time.time()
h = hash_password("FedfinaAdmin@1234")
print(f"Hash time: {time.time() - start:.3f}s")

start = time.time()
verify_password("FedfinaAdmin@1234", h)
print(f"Verify time: {time.time() - start:.3f}s")
