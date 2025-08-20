import requests
from io import BytesIO
from PIL import Image
import numpy as np
import torch
import folder_paths
import time

class WebhookImageSenderNode:
    def __init__(self):
        self.output_dir = folder_paths.get_output_directory()
        self.type = "output"

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "images": ("IMAGE",),
                "webhook_url": ("STRING", {
                    "multiline": False,
                    "default": "https://hkdk.events/gytqe0bmbtxetr"
                }),
                "secret_key": ("STRING", {
                    "multiline": False,
                    "default": ""
                }),
                "workflow_id": ("STRING", {
                    "multiline": False,
                    "default": ""
                }),
                "timeout": ("INT", {
                    "default": 10,
                    "min": 1,
                    "max": 60
                }),
                "save_as_png": ("BOOLEAN", {
                    "default": True
                }),
            },
        }

    RETURN_TYPES = ("IMAGE",)
    RETURN_NAMES = ("images",)
    FUNCTION = "send_images"
    OUTPUT_NODE = True
    CATEGORY = "image/webhooks"

    def send_images(self, images, webhook_url, secret_key, workflow_id, timeout, save_as_png):
        results = []
        
        try:
            # Convert batch of images
            for image in images:
                # Convert tensor to PIL Image
                i = 255. * image.cpu().numpy()
                img = Image.fromarray(np.clip(i, 0, 255).astype(np.uint8))
                
                # Convert RGB if needed
                if img.mode != 'RGB':
                    img = img.convert('RGB')
                
                # Save image to in-memory bytes
                img_byte_arr = BytesIO()
                if save_as_png:
                    img.save(img_byte_arr, format='PNG')
                    content_type = 'image/png'
                else:
                    img.save(img_byte_arr, format='JPEG', quality=95)
                    content_type = 'image/jpeg'
                
                img_byte_arr.seek(0)  # Reset pointer to start of buffer
                
                # Prepare request data
                files = {'image': ('image', img_byte_arr.getvalue(), content_type)}
                headers = {}
                
                if secret_key:
                    headers['Authorization'] = f'Bearer {secret_key}'
                
                if workflow_id:
                    headers['X-Workflow-ID'] = workflow_id
                
                try:
                    # Send POST request
                    response = requests.post(
                        webhook_url,
                        files=files,
                        headers=headers,
                        timeout=timeout
                    )
                    response.raise_for_status()
                    print(f"Successfully sent image to webhook. Response: {response.status_code}")
                except requests.exceptions.RequestException as e:
                    print(f"Failed to send image to webhook: {str(e)}")
                
                results.append(image)
                
        except Exception as e:
            print(f"Error processing images: {str(e)}")
            # Return original images if there's an error
            return (images,)

        return (torch.stack(results),)

NODE_CLASS_MAPPINGS = {
    "WebhookImageSenderNode": WebhookImageSenderNode
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "WebhookImageSenderNode": "📤 Webhook Image Sender"
}