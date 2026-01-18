import configs.DefaultConfig as defaultConfig
from google import genai

client = genai.Client(api_key=defaultConfig.GEMINI_SDK)

print("--- กำลังดึงรายชื่อโมเดล... ---")
try:
    # คำสั่งดึงรายการโมเดลของ SDK ใหม่
    for model in client.models.list():
        # ปริ้นท์ชื่อโมเดลออกมาเลย
        print(f"Found model: {model.name}")
        
except Exception as e:
    print(f"Error: {e}")