# check_image_gen.py - asli image generation ka quick check
import io

from PIL import Image

from blog_agent.image_gen import generate_image

prompt = "A clean flat diagram on a white background: three boxes labeled Input, Model, Output connected by arrows"
try:
    data, provider = generate_image(prompt)
    image = Image.open(io.BytesIO(data))
    print("OK provider:", provider, "| size:", image.size, "| format:", image.format, "| bytes:", len(data))
except Exception as err:
    print("FAIL:", str(err)[:300])
