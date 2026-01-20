import gradio as gr
import os
import logging
from dotenv import load_dotenv
from src.infrastructure.vlm_client import VLMClient
from src.infrastructure.notifications import ConsoleNotificationProvider
from src.services.inspector_service import InspectorService

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')

# Load environment variables
load_dotenv()

# Configuration (Defaults to Ollama local URL)
VLM_BASE_URL = os.getenv("VLM_BASE_URL", "http://localhost/v1")
VLM_API_KEY = os.getenv("VLM_API_KEY", "ollama")
VLM_MODEL = os.getenv("VLM_MODEL", "llava")

# Dependency Injection
vlm_client = VLMClient(base_url=VLM_BASE_URL, api_key=VLM_API_KEY, model_name=VLM_MODEL)
notifier = ConsoleNotificationProvider()
inspector_service = InspectorService(vlm_client, notifier)

def analyze_image(image):
    if image is None:
        return "Please upload an image."
    
    # Gradio provides images as numpy arrays or file paths depending on 'type'
    # We'll save it temporarily to a file for the VLM client
    temp_path = "temp_inspection.jpg"
    import PIL.Image
    if isinstance(image, str): # file path
        temp_path = image
    else:
        img = PIL.Image.fromarray(image)
        img.save(temp_path)
    
    result = inspector_service.process_image(temp_path)
    
    if result:
        status = "🚨 ALERT SENT" if result.notify_house_keeper else "✅ ALL CLEAR"
        items = ", ".join(result.items_found) if result.items_found else "None"
        output = f"Status: {status}\nItems: {items}"
        if result.summary:
            output += f"\n\nSummary: {result.summary}"
        return output
    return "Failed to analyze image."

def analyze_video(video):
    """Analyze uploaded video file"""
    if video is None:
        return "Please upload a video file."
    
    try:
        # Gradio provides video as a file path
        result = inspector_service.process_video(video)
        
        if result:
            status = "🚨 ALERT SENT" if result.notify_house_keeper else "✅ ALL CLEAR"
            items = ", ".join(result.items_found) if result.items_found else "None"
            output = f"Status: {status}\nItems Found: {items}"
            if result.summary:
                output += f"\n\nDetailed Analysis:\n{result.summary}"
            return output
        return "Failed to analyze video."
    except Exception as e:
        logger.error(f"Video analysis error: {e}")
        return f"Error analyzing video: {str(e)}"

# Gradio UI Construction
with gr.Blocks(title="Hotel AI Housekeeping Inspector") as demo:
    gr.Markdown("# 🏨 Hotel Housekeeping AI Inspector")
    gr.Markdown("Visual Monitoring System for Corridor Compliance - Powered by Qwen3-VL-30B")
    
    with gr.Tabs():
        with gr.TabItem("📸 Image Upload"):
            gr.Markdown("### Upload a CCTV Snapshot for Analysis")
            with gr.Row():
                image_input = gr.Image(label="CCTV Snapshot", height=400)
                output_text = gr.Textbox(label="Inspection Report", lines=15)
            analyze_btn = gr.Button("Inspect Corridor", variant="primary")
            analyze_btn.click(fn=analyze_image, inputs=image_input, outputs=output_text)
        
        with gr.TabItem("🎬 Video Upload"):
            gr.Markdown("### Upload Video Footage for Comprehensive Analysis")
            gr.Markdown("Supported formats: MP4, AVI, MOV, WEBM")
            with gr.Row():
                video_input = gr.Video(label="CCTV Video Footage", height=400)
                video_output = gr.Textbox(label="Video Analysis Report", lines=15)
            video_analyze_btn = gr.Button("Analyze Video", variant="primary")
            video_analyze_btn.click(fn=analyze_video, inputs=video_input, outputs=video_output)
            gr.Markdown("*Note: Video analysis may take longer depending on video length*")
            
        with gr.TabItem("📹 Live Stream"):
            gr.Markdown("### 🎥 Webcam / RTSP Stream Integration")
            gr.Markdown("Live monitoring from webcam or IP cameras")
            live_input = gr.Image(label="Live Stream Feed", sources=["webcam"], streaming=True, height=400)
            live_output = gr.Textbox(label="Real-time Status", lines=15)
            # In a real implementation, we would use a background task or frame-skipping logic
            live_input.change(fn=analyze_image, inputs=live_input, outputs=live_output)

if __name__ == "__main__":
    demo.launch(server_name="0.0.0.0", server_port=7860)
