import os
from dotenv import load_dotenv
load_dotenv()

print("TTN_APP_ID =", os.getenv("TTN_APP_ID"))
print("TTN_DEVICE_ID =", os.getenv("TTN_DEVICE_ID"))
print("TTN_API_KEY =", os.getenv("TTN_API_KEY"))
