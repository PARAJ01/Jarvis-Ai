import asyncio
from random import randint
from PIL import Image
import requests
from dotenv import get_key
import os
from time import sleep

def open_images(prompt):
    folder_path = r'Data'# folder where the ikages are stored
    prompt = prompt.replace(" ","_")# replace spaces in prompt with _

    # generate filenames for the images
    Files = [f"{prompt}{i}.jpg" for i in range(1,5)]

    for jpg_file in Files:
        image_path = os.path.join(folder_path, jpg_file)

        try:
            img = Image.open(image_path)
            print(f"Opening image: {image_path}")
            img.show()
            sleep(1) # pause for 1 sec for showing img
        except IOError:
            print(f"Unable to open {image_path}")


#API details for the Hugging Face Stable Diffusion model 
API_URL = "https://huggingface.co/spaces/stabilityai/stable-diffusion" 
headers = {"Authorization": f"Bearer (get_key('.env', 'Hugging FaceAPIKey')}"}