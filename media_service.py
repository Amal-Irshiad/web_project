# media_service.py
import requests
import os

def download_file(url, save_path):
    response = requests.get(url)
    os.makedirs(os.path.dirname(save_path), exist_ok=True)
    with open(save_path, "wb") as f:
        f.write(response.content)
    return save_path

