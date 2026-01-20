import gradio as gr
import os
import logging
from dotenv import load_dotenv
from src.infrastructure.vlm_client import VLMClient
from src.infrastructure.notifications import ConsoleNotificationProvider
from src.services.analysis_service import AnalysisService
from src.services.inspector_service import InspectorService
from src.domain.models import AnalysisMode

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Load environment variables
load_dotenv()

# Configuration
VLM_BASE_URL = os.getenv("VLM_BASE_URL", "http://localhost/v1")
VLM_API_KEY = os.getenv("VLM_API_KEY", "ollama")
VLM_MODEL = os.getenv("VLM_MODEL", "llava")

# Dependency Injection
vlm_client = VLMClient(base_url=VLM_BASE_URL, api_key=VLM_API_KEY, model_name=VLM_MODEL)
notifier = ConsoleNotificationProvider()

# New plugin-based service
analysis_service = AnalysisService(vlm_client, notifier)

# Legacy service for backward compatibility
inspector_service = InspectorService(vlm_client, notifier)

# Legacy service for backward compatibility
inspector_service = InspectorService(vlm_client, notifier)

def analyze_image_with_mode(image, mode):
    """Analyze image with selected analysis mode"""
    if image is None:
        return "Please upload an image."
    
    try:
        # Save image temporarily
        temp_path = "temp_analysis.jpg"
        import PIL.Image
        if isinstance(image, str):  # file path
            temp_path = image
        else:
            img = PIL.Image.fromarray(image)
            img.save(temp_path)
        
        # Convert mode string to enum
        analysis_mode = AnalysisMode(mode)
        
        # Analyze with the selected analyzer
        result = analysis_service.analyze_image(temp_path, analysis_mode)
        
        if result:
            analyzer = analysis_service.get_analyzer(analysis_mode)
            return analyzer.format_output(result)
        return "Failed to analyze image."
    except Exception as e:
        logger.error(f"Image analysis error: {e}")
        return f"Error: {str(e)}"

def analyze_video_with_mode(video, mode):
    """Analyze video with selected analysis mode"""
    if video is None:
        return "Please upload a video file."
    
    try:
        # Convert mode string to enum
        analysis_mode = AnalysisMode(mode)
        
        # Analyze with the selected analyzer
        result = analysis_service.analyze_video(video, analysis_mode, num_frames=8)
        
        if result:
            analyzer = analysis_service.get_analyzer(analysis_mode)
            return analyzer.format_output(result)
        return "Failed to analyze video."
    except Exception as e:
        logger.error(f"Video analysis error: {e}")
        return f"Error: {str(e)}"

# Legacy functions for backward compatibility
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
with gr.Blocks(title="AI Visual Analysis System", theme=gr.themes.Soft()) as demo:
    gr.Markdown("# 🤖 AI-Powered Visual Analysis System")
    gr.Markdown("Multi-Purpose Computer Vision Analysis - Powered by Qwen3-VL-30B")
    
    # Mode selection at the top
    with gr.Row():
        mode_selector = gr.Radio(
            choices=[
                ("🏨 Hotel Corridor Inspector", AnalysisMode.HOTEL_CORRIDOR.value),
                ("🚗 Road Accident Detector", AnalysisMode.ROAD_ACCIDENT.value)
            ],
            value=AnalysisMode.HOTEL_CORRIDOR.value,
            label="Select Analysis Mode",
            info="Choose the type of analysis to perform"
        )
    
    with gr.Tabs():
        with gr.TabItem("📸 Image Analysis"):
            gr.Markdown("### Upload an Image for Analysis")
            with gr.Row():
                with gr.Column():
                    image_input = gr.Image(label="Upload Image", height=400)
                    image_analyze_btn = gr.Button("Analyze Image", variant="primary", size="lg")
                with gr.Column():
                    image_output = gr.Textbox(label="Analysis Report", lines=20, show_copy_button=True)
            
            image_analyze_btn.click(
                fn=analyze_image_with_mode,
                inputs=[image_input, mode_selector],
                outputs=image_output
            )
        
        with gr.TabItem("🎬 Video Analysis"):
            gr.Markdown("### Upload Video Footage for Comprehensive Analysis")
            gr.Markdown("Supported formats: MP4, AVI, MOV, WEBM")
            with gr.Row():
                with gr.Column():
                    video_input = gr.Video(label="Upload Video", height=400)
                    video_analyze_btn = gr.Button("Analyze Video", variant="primary", size="lg")
                    gr.Markdown("*Note: Video analysis extracts 8 key frames and may take 30-60 seconds*")
                with gr.Column():
                    video_output = gr.Textbox(label="Video Analysis Report", lines=20, show_copy_button=True)
            
            video_analyze_btn.click(
                fn=analyze_video_with_mode,
                inputs=[video_input, mode_selector],
                outputs=video_output
            )
        
        with gr.TabItem("ℹ️ About"):
            gr.Markdown("""
            ## Available Analysis Modes
            
            ### 🏨 Hotel Corridor Inspector
            - Monitors hotel corridors for housekeeping compliance
            - Detects items left outside rooms
            - Assesses cleanliness and maintenance
            - Alerts housekeeping staff when needed
            
            ### 🚗 Road Accident Detector
            - Detects traffic accidents and collisions
            - Assesses accident severity
            - Identifies vehicles and hazards involved
            - Determines emergency response requirements
            
            ## How to Use
            1. Select your desired analysis mode from the dropdown
            2. Choose between Image or Video Analysis
            3. Upload your media file
            4. Click the analyze button
            5. Review the detailed analysis report
            
            ## System Architecture
            - **Plugin-Based Design**: Easy to add new analysis modes
            - **Standard Response Format**: Consistent output across all analyzers
            - **Frame Extraction**: Videos are analyzed using key frame sampling
            - **Extensible**: Simple to add new analyzer plugins
            """)
    
    gr.Markdown("---")
    gr.Markdown("*Powered by Vision Language Models | Extensible Architecture*")

if __name__ == "__main__":
    demo.launch(server_name="0.0.0.0", server_port=7860)
