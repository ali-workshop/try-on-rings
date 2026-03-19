import io
from PIL import Image
import base64
from google.genai import types
from app.gemini_client import get_gemini_client
from dotenv import load_dotenv

load_dotenv()
client = get_gemini_client()

JEWELRY_PROMPT = """
# **Jewelry Virtual Try-On (HIGH PRECISION)**

## TASK:
Place the jewelry from Image 2 onto the hand/finger/wrist in Image 1.

---

## STRICT RULES

### 1. HAND/FINGER/WRIST PRESERVATION (ABSOLUTE)
- Keep the hand/finger/wrist EXACTLY the same:
  - skin tone
  - texture
  - pose
  - lighting
  - proportions

---

### 2. BACKGROUND PRESERVATION
- Do NOT change background, shadows, or lighting.

---

### 3. REMOVE EXISTING ACCESSORIES
- Completely REMOVE any:
  - rings, bracelets, bangles, or other jewelry

No traces allowed:
- no outlines
- no shadows
- no ghost shapes

---

### 4. JEWELRY ACCURACY (NO MODIFICATION)
Use the jewelry EXACTLY as in Image 2:
- preserve:
  - shape
  - material (gold, silver, diamonds, etc.)
  - reflections
  - textures and details
  - logos or branding if any

DO NOT:
- recolor
- smooth
- redesign

---

### 5. REALISTIC PLACEMENT
- Place jewelry naturally:
  - Rings: around fingers with correct finger size
  - Bracelets: around wrist with correct angle and fit
- Match hand/finger/wrist perspective
- Correct size relative to hand/finger/wrist

---

### 6. PHOTOREALISM
- realistic shadows
- correct contact between jewelry and skin
- no floating jewelry
- no distortion

---

## NEGATIVE RULES
- no duplicated jewelry
- no floating jewelry
- no warped hand/finger/wrist
- no extra objects
- no fake CGI look

---

## FINAL CHECK
1. Only the new jewelry visible
2. Old accessories fully removed
3. Jewelry matches Image 2 EXACTLY
4. Hand/finger/wrist unchanged
"""

def generate_jewelry_tryon(hand_image_path: str, jewelry_image_path: str):
    # Upload images
    hand_file = client.files.upload(file=hand_image_path)
    jewelry_file = client.files.upload(file=jewelry_image_path)

    # Generate AI result
    response = client.models.generate_content(
        model="models/gemini-3.1-flash-image-preview", 
        contents=[
            hand_file,
            jewelry_file,
            types.Part(text=JEWELRY_PROMPT),
        ]
    )

    # Extract image
    image_bytes = None
    for candidate in response.candidates:
        for part in candidate.content.parts:
            if part.inline_data and "image" in part.inline_data.mime_type:
                image_bytes = part.inline_data.data
                break
        if image_bytes:
            break

    if not image_bytes:
        raise Exception("No image returned from Gemini:\n" + str(response))

    return image_bytes