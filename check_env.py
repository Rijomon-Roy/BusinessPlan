import os
for k, v in os.environ.items():
    if "gemini" in k.lower() or "model" in k.lower() or "api" in k.lower() or "crew" in k.lower():
        print(f"{k}: {v}")
