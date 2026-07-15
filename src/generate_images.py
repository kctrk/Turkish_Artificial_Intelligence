import pathlib
import torch
import asyncio
from diffusers import StableDiffusionPipeline
 
 
async def generate_image(user_message: str) -> str:
    model_id = "CompVis/stable-diffusion-v1-4"
    if torch.cuda.is_available():
        pipe_model = StableDiffusionPipeline.from_pretrained(model_id, torch_dtype=torch.float16)
        pipe_model = pipe_model.to("cuda")
    else:
        pipe_model = StableDiffusionPipeline.from_pretrained(model_id)
 
    result = await asyncio.to_thread(pipe_model, user_message)
    result_image = result.images[0]
 
    generate_images_dir = pathlib.Path("generated_images")
    generate_images_dir.mkdir(exist_ok=True)
    output_path = generate_images_dir / "generated_image.png"
    result_image.save(output_path)
    string_path = str(output_path)
 
    return string_path