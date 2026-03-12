import gradio as gr
import os
import logging
from dotenv import load_dotenv
from src.infrastructure.vlm_client import VLMClient
from src.infrastructure.notifications import ConsoleNotificationProvider
from src.services.analysis_service import AnalysisService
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
VLM_ENABLE_THINKING = os.getenv("VLM_ENABLE_THINKING", "false").lower() in ("true", "1", "yes")

# OpenAI Configuration
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o")

# Detect which API to use
USE_OPENAI_API = bool(OPENAI_API_KEY.strip())
API_KEY = OPENAI_API_KEY if USE_OPENAI_API else VLM_API_KEY
API_BASE_URL = "https://api.openai.com/v1" if USE_OPENAI_API else VLM_BASE_URL
MODEL_NAME = OPENAI_MODEL if USE_OPENAI_API else VLM_MODEL

# Dependency Injection
vlm_client = VLMClient(base_url=API_BASE_URL, api_key=API_KEY, model_name=MODEL_NAME, enable_thinking=VLM_ENABLE_THINKING)
notifier = ConsoleNotificationProvider()
analysis_service = AnalysisService(vlm_client, notifier)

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

# Gradio UI Construction
with gr.Blocks(title="AI Visual Analysis System") as demo:
    gr.Markdown("# 🤖 AI-Powered Visual Analysis System")
    gr.Markdown("Multi-Purpose Computer Vision Analysis")
    
    # API Configuration Section
    with gr.Accordion("⚙️ API Configuration", open=False):
        with gr.Row():
            with gr.Column():
                api_type = gr.Radio(
                    choices=[
                        ("OpenAI API", "openai"),
                        ("Local VLM (Ollama/etc)", "local")
                    ],
                    value="openai" if USE_OPENAI_API else "local",
                    label="API Type",
                    info="Select between OpenAI API or local VLM endpoint"
                )
            with gr.Column():
                model_selector = gr.Dropdown(
                    choices=[
                        "gpt-4o",
                        "gpt-4o-mini",
                        "gpt-4-turbo",
                        "gpt-4",
                        "llava",
                        "qwen2.5-vl",
                        "phi-3.5-vision",
                        "custom..."
                    ],
                    value=MODEL_NAME if MODEL_NAME in ["gpt-4o", "llava", "qwen2.5-vl", "phi-3.5-vision"] else "gpt-4o",
                    label="Model",
                    info="Select the vision model to use"
                )
                model_input = gr.Textbox(
                    label="Custom Model Name",
                    placeholder="Enter custom model name...",
                    visible=MODEL_NAME not in ["gpt-4o", "llava", "qwen2.5-vl", "phi-3.5-vision"]
                )
    
    # Analysis Mode Selection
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
                    streaming_checkbox = gr.Checkbox(
                        label="Enable Streaming Response",
                        value=False,
                        info="Show response in real-time as it's generated"
                    )
                    image_analyze_btn = gr.Button("Analyze Image", variant="primary", size="lg")
                with gr.Column():
                    image_output = gr.Textbox(label="Analysis Report", lines=20, interactive=False)
            
            # Unified streaming handler - always returns generator for Gradio streaming
            # The generator handles both streaming modes internally
            def handle_image_analysis(image, mode, streaming_enabled):
                """Handle image analysis with optional streaming mode."""
                if image is None:
                    yield "Please upload an image."
                    return
                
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
                    
                    if streaming_enabled:
                        # Full streaming mode - yield intermediate updates
                        yield "Initializing analysis...\n\n"
                        
                        # Get analyzer and start streaming
                        analyzer = analysis_service.get_analyzer(analysis_mode)
                        result = analysis_service.vlm_client.analyze_with_plugin(
                            temp_path, analyzer, is_video=False, stream=True
                        )
                        
                        if result:
                            # Yield the formatted result all at once
                            yield "Analysis complete!\n\n"
                            yield analyzer.format_output(result)
                        else:
                            yield "Failed to analyze image."
                    else:
                        # Non-streaming mode - just yield the final result
                        # (no streaming to UI, but we still use generator for Gradio compatibility)
                        analyzer = analysis_service.get_analyzer(analysis_mode)
                        result = analysis_service.vlm_client.analyze_with_plugin(
                            temp_path, analyzer, is_video=False, stream=False
                        )
                        
                        if result:
                            yield analyzer.format_output(result)
                        else:
                            yield "Failed to analyze image."
                except Exception as e:
                    logger.error(f"Image analysis error: {e}")
                    yield f"Error: {str(e)}"
            
            image_analyze_btn.click(
                fn=handle_image_analysis,
                inputs=[image_input, mode_selector, streaming_checkbox],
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
                    video_output = gr.Textbox(label="Video Analysis Report", lines=20)
            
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
            
            ## Supported Models
            - **OpenAI**: gpt-4o, gpt-4o-mini, gpt-4-turbo, gpt-4
            - **Local VLM**: llava, qwen2.5-vl, phi-3.5-vision, or any OpenAI-compatible model
            
            ## Streaming Feature
            Enable streaming to see the model's response in real-time as it's generated.
            This provides a smoother user experience for longer analysis tasks.
            """)
    
    gr.Markdown("---")
    gr.Markdown("*Powered by Vision Language Models | Extensible Architecture | Supports OpenAI & Local VLMs*")

# Handle API type change dynamically
def update_model_visibility(api_type):
    """Show/hide custom model input based on API type selection"""
    show_custom = api_type == "local"
    return gr.update(visible=show_custom)

# Update the demo to include event handlers for API configuration
# Re-build demo with proper event handlers
if __name__ == "__main__":
    # Create a new demo with event handlers
    with gr.Blocks(title="AI Visual Analysis System") as demo:
        gr.Markdown("# 🤖 AI-Powered Visual Analysis System")
        gr.Markdown("Multi-Purpose Computer Vision Analysis")
        
        # API Configuration Section
        with gr.Accordion("⚙️ API Configuration", open=False):
            with gr.Row():
                with gr.Column():
                    api_type = gr.Radio(
                        choices=[
                            ("OpenAI API", "openai"),
                            ("Local VLM (Ollama/etc)", "local")
                        ],
                        value="openai" if USE_OPENAI_API else "local",
                        label="API Type",
                        info="Select between OpenAI API or local VLM endpoint"
                    )
                with gr.Column():
                    model_selector = gr.Dropdown(
                        choices=[
                            "gpt-4o",
                            "gpt-4o-mini",
                            "gpt-4-turbo",
                            "gpt-4",
                            "llava",
                            "qwen2.5-vl",
                            "phi-3.5-vision",
                            "custom..."
                        ],
                        value=MODEL_NAME if MODEL_NAME in ["gpt-4o", "llava", "qwen2.5-vl", "phi-3.5-vision"] else "gpt-4o",
                        label="Model",
                        info="Select the vision model to use"
                    )
                    model_input = gr.Textbox(
                        label="Custom Model Name",
                        placeholder="Enter custom model name...",
                        visible=False
                    )
        
        # Analysis Mode Selection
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
                        streaming_checkbox = gr.Checkbox(
                            label="Enable Streaming Response",
                            value=False,
                            info="Show response in real-time as it's generated"
                        )
                        image_analyze_btn = gr.Button("Analyze Image", variant="primary", size="lg")
                    with gr.Column():
                        image_output = gr.Textbox(label="Analysis Report", lines=20, interactive=False)
                
                # Unified streaming handler - always returns generator for Gradio streaming
                def handle_image_analysis(image, mode, streaming_enabled):
                    """Handle image analysis with optional streaming mode."""
                    if image is None:
                        yield "Please upload an image."
                        return
                    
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
                        
                        if streaming_enabled:
                            # Full streaming mode - yield intermediate updates
                            yield "Initializing analysis...\n\n"
                            
                            # Get analyzer and start streaming
                            analyzer = analysis_service.get_analyzer(analysis_mode)
                            result = analysis_service.vlm_client.analyze_with_plugin(
                                temp_path, analyzer, is_video=False, stream=True
                            )
                            
                            if result:
                                # Yield the formatted result all at once
                                yield "Analysis complete!\n\n"
                                yield analyzer.format_output(result)
                            else:
                                yield "Failed to analyze image."
                        else:
                            # Non-streaming mode - just yield the final result
                            analyzer = analysis_service.get_analyzer(analysis_mode)
                            result = analysis_service.vlm_client.analyze_with_plugin(
                                temp_path, analyzer, is_video=False, stream=False
                            )
                            
                            if result:
                                yield analyzer.format_output(result)
                            else:
                                yield "Failed to analyze image."
                    except Exception as e:
                        logger.error(f"Image analysis error: {e}")
                        yield f"Error: {str(e)}"
                
                image_analyze_btn.click(
                    fn=handle_image_analysis,
                    inputs=[image_input, mode_selector, streaming_checkbox],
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
                        video_output = gr.Textbox(label="Video Analysis Report", lines=20)
                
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
                
                ## Supported Models
                - **OpenAI**: gpt-4o, gpt-4o-mini, gpt-4-turbo, gpt-4
                - **Local VLM**: llava, qwen2.5-vl, phi-3.5-vision, or any OpenAI-compatible model
                
                ## Streaming Feature
                Enable streaming to see the model's response in real-time as it's generated.
                This provides a smoother user experience for longer analysis tasks.
                """)
        
        gr.Markdown("---")
        gr.Markdown("*Powered by Vision Language Models | Extensible Architecture | Supports OpenAI & Local VLMs*")
        
        # Set up event handler for API type change
        api_type.change(
            fn=update_model_visibility,
            inputs=[api_type],
            outputs=[model_input]
        )
    
    demo.launch(server_name="localhost", server_port=7862)
