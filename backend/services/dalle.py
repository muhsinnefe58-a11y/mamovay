import os
import base64
from openai import AsyncOpenAI
from PIL import Image
import io


class DALLEService:
    def __init__(self):
        self.client = AsyncOpenAI(api_key=os.getenv("OPENAI_API_KEY"))

    async def generate_from_image(
        self,
        image_bytes: bytes,
        prompt: str,
        size: str = "1024x1024"
    ) -> str:
        b64_image = base64.b64encode(image_bytes).decode("utf-8")

        response = await self.client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": f"Create a detailed image prompt based on this photo and the user's request. User request: {prompt}. Output ONLY the image prompt, nothing else."},
                        {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{b64_image}"}}
                    ]
                }
            ],
            max_tokens=500
        )

        enhanced_prompt = response.choices[0].message.content

        img_response = await self.client.images.generate(
            model="dall-e-3",
            prompt=enhanced_prompt,
            n=1,
            size=size,
            quality="standard",
            response_format="b64_json"
        )

        return img_response.data[0].b64_json

    async def generate_from_prompt(
        self,
        prompt: str,
        size: str = "1024x1024"
    ) -> str:
        response = await self.client.images.generate(
            model="dall-e-3",
            prompt=prompt,
            n=1,
            size=size,
            quality="standard",
            response_format="b64_json"
        )
        return response.data[0].b64_json

    async def remove_background(self, image_bytes: bytes) -> str:
        return await self.generate_from_image(image_bytes, "Remove the background completely. Keep only the main subject with a clean white/transparent background.")

    async def apply_style(self, image_bytes: bytes, style_prompt: str) -> str:
        return await self.generate_from_image(image_bytes, f"Transform into {style_prompt}. Keep same subjects and composition.")

    async def remove_object(self, image_bytes: bytes, object_name: str) -> str:
        return await self.generate_from_image(image_bytes, f"Remove the {object_name} from this image. Fill background naturally.")

    async def add_object(self, image_bytes: bytes, object_description: str) -> str:
        return await self.generate_from_image(image_bytes, f"Add {object_description} to this image naturally, matching lighting and style.")

    async def apply_filter(self, image_bytes: bytes, filter_prompt: str) -> str:
        return await self.generate_from_image(image_bytes, filter_prompt)

    def get_style_prompts(self) -> dict:
        return {
            "impressionist": "Impressionist painting style with visible brushstrokes and light emphasis",
            "pop_art": "Pop Art style with bold colors and Ben-Day dots",
            "watercolor": "Delicate watercolor painting with soft edges",
            "oil_painting": "Classical oil painting with rich textures",
            "anime": "Japanese anime/manga style with vibrant colors",
            "cyberpunk": "Cyberpunk style with neon lights and futuristic elements",
            "vintage": "Vintage retro style with faded colors and film grain",
            "minimalist": "Minimalist style with clean lines and limited colors"
        }

    def get_filter_prompts(self) -> dict:
        return {
            "beauty": "Professional beauty enhancement: smooth skin, brighten eyes, color correction",
            "warm": "Warm color temperature with golden tones",
            "cool": "Cool blue tones with crisp details",
            "dramatic": "Dramatic high-contrast with deep shadows",
            "black_and_white": "Elegant black and white with rich tones",
            "sepia": "Warm sepia tone vintage photograph look",
            "vignette": "Subtle vignette darkening edges"
        }
