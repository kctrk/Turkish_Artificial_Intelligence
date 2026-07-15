import cv2
import base64
import asyncio
from io import BytesIO
from PIL import Image
from langchain_ollama import ChatOllama
from langchain_core.messages import HumanMessage

async def capture_webcam_frame() -> str:
    """Webcam'den tek kare alıp base64 JPEG olarak döndürür."""
    def _capture():
        cap = cv2.VideoCapture(0)
        if not cap.isOpened():
            raise RuntimeError("Webcam açılamadı. Kamera bağlı mı?")
        ret, frame = cap.read()
        cap.release()
        if not ret:
            raise RuntimeError("Webcam'den görüntü alınamadı.")

        
        frame = cv2.flip(frame, 1)
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        pil_image = Image.fromarray(frame_rgb)
        pil_image = pil_image.resize((640, 480))

        buffered = BytesIO()
        pil_image.save(buffered, format="JPEG", quality=85)
        img_b64 = base64.b64encode(buffered.getvalue()).decode("utf-8")
        return img_b64

    img_b64 = await asyncio.to_thread(_capture)
    return img_b64

async def analyze_webcam_frame(user_message: str, model_name: str = "llava") -> str:
    """Webcam görüntüsünü vision model ile analiz eder."""
    try:
        img_b64 = await capture_webcam_frame()

        content = [
            {
                "type": "image_url",
                "image_url": {"url": f"data:image/jpeg;base64,{img_b64}"},
            },
            {
                "type": "text",
                "text": user_message or "Bu görüntüde ne görüyorsun?",
            },
        ]

        llm = ChatOllama(model=model_name, temperature=0.3)
        message = HumanMessage(content=content)
        response = await llm.ainvoke([message])

        return response.content

    except Exception as e:
        print(f"[Webcam Hatası]: {e}")
        return f"Webcam analizi yapılamadı: {e}"