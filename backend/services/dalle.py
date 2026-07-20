import os
import base64
from openai import AsyncOpenAI
from PIL import Image
import io


class DALLEService:
    def __init__(self):
        self.client = AsyncOpenAI(api_key=os.getenv("OPENAI_API_KEY"))

    async def edit_image(
        self,
        image_bytes: bytes,
        prompt: str,
        mask_bytes: bytes = None,
        size: str = "1024x1024"
    ) -> str:
        kwargs = {
            "model": "dall-e-3",
            "image": self._bytes_to_file(image_bytes, "image.png"),
            "prompt": prompt,
            "n": 1,
            "size": size,
            "response_format": "b64_json"
        }

        if mask_bytes:
            kwargs["mask"] = self._bytes_to_file(mask_bytes, "mask.png")

        response = await self.client.images.edit(**kwargs)
        return response.data[0].b64_json

    async def generate_image(
        self,
        prompt: str,
        size: str = "1024x1024",
        quality: str = "standard"
    ) -> str:
        response = await self.client.images.generate(
            model="dall-e-3",
            prompt=prompt,
            n=1,
            size=size,
            quality=quality,
            response_format="b64_json"
        )
        return response.data[0].b64_json

    async def remove_background(self, image_bytes: bytes) -> str:
        prompt = (
            "Remove the background from this image. "
            "Keep the main subject intact with a transparent or clean white background. "
            "Maintain the original quality and details of the subject."
        )
        return await self.edit_image(image_bytes, prompt)

    async def apply_style(
        self,
        image_bytes: bytes,
        style_prompt: str
    ) -> str:
        prompt = f"Transform this photo into {style_prompt} style. Keep the original composition and subjects but apply the artistic style."
        return await self.edit_image(image_bytes, prompt)

    async def remove_object(
        self,
        image_bytes: bytes,
        object_name: str
    ) -> str:
        prompt = (
            f"Remove the {object_name} from this image. "
            "Fill in the background naturally where the object was. "
            "Make it look as if the object was never there."
        )
        return await self.edit_image(image_bytes, prompt)

    async def add_object(
        self,
        image_bytes: bytes,
        object_description: str
    ) -> str:
        prompt = (
            f"Add {object_description} to this image naturally. "
            "Make it blend seamlessly with the existing scene. "
            "Match the lighting, style, and perspective of the original photo."
        )
        return await self.edit_image(image_bytes, prompt)

    async def apply_filter(
        self,
        image_bytes: bytes,
        filter_prompt: str
    ) -> str:
        prompt = f"Apply this effect to the image: {filter_prompt}. Enhance the photo while maintaining its original composition."
        return await self.edit_image(image_bytes, prompt)

    def _bytes_to_file(self, data: bytes, filename: str) -> io.BytesIO:
        buffer = io.BytesIO(data)
        buffer.name = filename
        return buffer

    def get_style_prompts(self) -> dict:
        return {
            "impressionist": "in the style of Impressionist painting with visible brushstrokes and emphasis on light and color",
            "pop_art": "in Pop Art style with bold colors, comic-like appearance, and Ben-Day dots",
            "watercolor": "as a delicate watercolor painting with soft edges and flowing colors",
            "oil_painting": "as a classical oil painting with rich textures and depth",
            "anime": "in Japanese anime/manga style with large eyes and vibrant colors",
            "cyberpunk": "in cyberpunk style with neon lights, futuristic elements, and dark atmosphere",
            "vintage": "in vintage retro style with faded colors and film grain effect",
            "minimalist": "in minimalist style with clean lines, simple shapes, and limited color palette"
        }

    def get_filter_prompts(self) -> dict:
        return {
            "beauty": "Apply professional beauty enhancement: smooth skin, brighten eyes, subtle color correction",
            "warm": "Apply warm color temperature with golden tones and enhanced saturation",
            "cool": "Apply cool blue tones with crisp details and enhanced clarity",
            "dramatic": "Apply dramatic high-contrast effect with deep shadows and bright highlights",
            "black_and_white": "Convert to elegant black and white with rich tonal range",
            "sepia": "Apply warm sepia tone for a nostalgic vintage photograph look",
            "vignette": "Apply subtle vignette effect darkening the edges to draw focus to the center"
        }
