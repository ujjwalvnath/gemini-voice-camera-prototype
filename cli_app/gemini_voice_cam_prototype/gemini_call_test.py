def call_gemini(client, user_text, image_bytes=None):
    prompt_text = (
        "You are a helpful assistant. The user said or typed:\n\n"
        f"\"{user_text}\"\n\n"
    )

    if image_bytes:
        prompt_text += (
            "They also provided a camera image. Please:\n"
            "1. Answer their question.\n"
            "2. Describe any relevant visual details.\n"
            "Respond concisely.\n"
        )
    else:
        prompt_text += "Please answer concisely.\n"

    parts = [prompt_text]

    if image_bytes:
        parts.append({
            "mime_type": "image/jpeg",
            "data": image_bytes
        })

    response = client.models.generate_content(
        model=GEMINI_MODEL,
        contents=parts,
    )

    return response.text

from google import genai
client = genai.Client(api_key="AIzaSyCEVgvra_NuqU_tZVNVv-DB3rpm3j-YbZA")

resp = client.models.generate_content(
    model="gemini-2.0-flash",
    contents=["Hello Gemini!"]
)

print(resp.text)
