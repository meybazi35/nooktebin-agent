import os
import pathlib
import sys
from gradio_client import Client
from PIL import Image

SPACE_ID = "black-forest-labs/FLUX.1-schnell"
OUT_DIR = pathlib.Path("noktebin-storyboard-image")
OUT_DIR.mkdir(parents=True, exist_ok=True)

default_prompt = """Create a premium, professional 2×2 visual storyboard for the Persian digital media brand «نکته‌بین» (Noktebin).

FORMAT: One square 1:1 composition containing four distinct cinematic frames arranged in a perfectly aligned 2×2 grid. Each frame represents one scene from a 12-second promotional motion-graphics advertisement.

VISUAL DIRECTION: High-end commercial motion graphics, sophisticated editorial design, modern cinematic lighting, polished 2.5D depth, smooth gradients, glassmorphism, elegant transitions, refined typography, subtle particles, professional visual hierarchy.

BRAND IDENTITY: A modern eye symbol representing awareness, critical thinking and fact-checking. Use a premium palette of deep navy, electric blue, cyan and subtle white highlights. The Persian brand name «نکته‌بین» must be clearly readable, correctly spelled and visually prominent.

FRAME 1 — VIRAL CONTENT (0–3 seconds):
A sleek modern smartphone floating against a dark cinematic background. Its screen displays a fast-moving social media feed with viral news cards, notifications and trending content. Dynamic motion trails and subtle light effects. The visual question: «هرچی وایرال شد، حتماً درسته؟»

FRAME 2 — PAUSE & VERIFY (3–7 seconds):
The motion freezes. A sophisticated pause symbol appears. A luminous magnifying glass scans a news card, revealing verification indicators and visual details. Strong contrast between confusion and clarity. Persian text: «قبل از باورش، مکث کن و بررسی کن.»

FRAME 3 — BRAND REVEAL (7–10 seconds):
Digital information cards elegantly converge into a glowing eye-shaped brand symbol. The official Persian wordmark «نکته‌بین» appears below the symbol, perfectly centered, with generous spacing. No overlap between the icon and typography. Premium cinematic brand reveal.

FRAME 4 — FINAL BRAND CARD (10–12 seconds):
A clean, memorable final composition featuring the eye symbol and the Persian wordmark «نکته‌بین». Below it, a clear call to action: «نکته‌بین رو دنبال کن.» Elegant lighting, balanced negative space and a polished professional advertising finish.

STRICT DESIGN REQUIREMENTS:
- All four frames must belong to one coherent visual identity.
- Preserve exact Persian spelling and readable typography.
- Never overlap the eye logo with the brand name.
- No distorted letters, random text, duplicate logos or clutter.
- Each frame must have its own clear visual focus.
- Professional advertising-agency quality.
- The result must look like a real production storyboard, not four unrelated pictures.
- Keep all four frames fully visible with clean grid separation.
- No watermarks."""

prompt_file = os.environ.get("PROMPT_FILE", "noktebin-visual-prompt.txt")
prompt = pathlib.Path(prompt_file).read_text(encoding="utf-8").strip() if pathlib.Path(prompt_file).exists() else default_prompt

def main():
    token = os.environ.get("HF_TOKEN", "").strip()
    if not token:
        raise SystemExit("Missing HF_TOKEN repository secret. Add it under Settings > Secrets and variables > Actions.")
    print("Connecting to the public Hugging Face ZeroGPU Space (token hidden)...")
    client = Client(SPACE_ID, hf_token=token)
    print("Submitting one 1024x1024 storyboard request...")
    result = client.predict(
        prompt=prompt,
        seed=42,
        randomize_seed=True,
        width=1024,
        height=1024,
        num_inference_steps=4,
        api_name="/infer",
    )
    if not isinstance(result, (list, tuple)) or not result:
        raise SystemExit(f"Unexpected Space response type: {type(result).__name__}")
    image_result = result[0]
    if isinstance(image_result, dict):
        source = image_result.get("path") or image_result.get("url")
    else:
        source = image_result
    if not source:
        raise SystemExit("The Space returned no image path.")
    source_path = pathlib.Path(str(source))
    if not source_path.exists():
        raise SystemExit("The Space response did not contain a downloadable local image path.")
    target = OUT_DIR / "storyboard.webp"
    with Image.open(source_path) as im:
        width, height = im.size
        im.convert("RGB").save(target, format="WEBP", quality=95, method=6)
    with Image.open(target) as im:
        im.verify()
    if width != height:
        raise SystemExit(f"Expected square image, received {width}x{height}.")
    if width < 1024:
        raise SystemExit(f"Expected at least 1024px, received {width}x{height}.")
    (OUT_DIR / "report.txt").write_text(
        f"provider=Hugging Face Spaces ZeroGPU\nspace={SPACE_ID}\nmodel=FLUX.1-schnell\nsize={width}x{height}\n",
        encoding="utf-8",
    )
    print(f"SUCCESS: {target} ({width}x{height})")

if __name__ == "__main__":
    main()
