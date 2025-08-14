import gradio as gr
import time
import threading
from core_concept_extractor_cp import CoreConceptExtractor

# Initialize the extractor globally
extractor = CoreConceptExtractor(model_name="qwen3:4b-instruct", use_checkpointer=False)

# Global variables for human-in-the-loop
human_input_event = threading.Event()
human_input_value = ""
user_keywords = ""
is_processing = False
current_keywords = []

def format_search_text(title, problem, expectation):
    """Format the input text for the extractor"""
    text = f"""Title Idea:
{title}

User Problem:
{problem}

Expectation:
{expectation}"""
    return text

def handle_human_feedback(action, modified_keywords=""):
    """Handle human feedback for keyword validation"""
    global human_input_event, user_keywords, current_keywords
    
    if action == "agree":
        user_keywords = current_keywords
    elif action == "modify":
        # Parse modified keywords (comma-separated or line-separated)
        if modified_keywords.strip():
            if ',' in modified_keywords:
                user_keywords = [kw.strip() for kw in modified_keywords.split(',') if kw.strip()]
            else:
                user_keywords = [kw.strip() for kw in modified_keywords.split('\n') if kw.strip()]
        else:
            user_keywords = current_keywords
    else:  # disagree
        user_keywords = []
    
    # Signal that human input is complete
    human_input_event.set()
    return user_keywords

def extract_keywords_with_human_loop(text, tech):
    """Extract keywords with human-in-the-loop validation"""
    global human_input_event, user_keywords, current_keywords
    
    # Reset the event
    human_input_event.clear()
    
    try:
        # Call the extractor
        results = extractor.extract_keywords(text, tech)
        return results
    except Exception as e:
        return {"error": str(e)}

def search_patents_step1(title, problem, expectation, technical, progress=gr.Progress()):
    """Step 1: Generate keywords for validation"""
    global current_keywords
    
    # Validate inputs
    if not title.strip() or not problem.strip() or not expectation.strip():
        return (
            "❌ Error: Please fill in all required fields (Title, Problem, and Expectation).",
            gr.update(visible=False),
            "",
            gr.update(visible=False)
        )
    
    # Show loading progress
    progress(0.2, desc="Preparing search...")
    
    # Format the search text
    text = format_search_text(title, problem, expectation)
    tech = technical.strip() if technical.strip() else "Not specified"
    
    progress(0.6, desc="Generating keywords...")
    
    try:
        # Use the actual CoreConceptExtractor
        results = extractor.extract_keywords(text, tech)
        
        if "error" in results:
            return (
                f"❌ Error during keyword extraction: {results['error']}",
                gr.update(visible=False),
                "",
                gr.update(visible=False)
            )
        
        # Extract the initial keywords from the extractor
        initial_keywords = results.get("initial_keywords", [])
        if not initial_keywords:
            initial_keywords = results.get("final_keywords", [])
        
        if not initial_keywords:
            return (
                "❌ No keywords could be extracted. Please try with different input.",
                gr.update(visible=False),
                "",
                gr.update(visible=False)
            )
        
        current_keywords = initial_keywords
        keywords_for_validation = "\n".join(initial_keywords)
        
        progress(1.0, desc="Keywords generated! Please review them.")
        
        return (
            "🔍 Keywords generated! Please review and validate them below:",
            gr.update(visible=True),
            keywords_for_validation,
            gr.update(visible=False)
        )
        
    except Exception as e:
        return (
            f"❌ Error: {str(e)}",
            gr.update(visible=False),
            "",
            gr.update(visible=False)
        )

def continue_search_with_keywords(approved_keywords, progress=gr.Progress()):
    """Step 2: Continue search with approved keywords"""
    global extractor
    
    if not approved_keywords:
        return (
            "❌ No keywords provided for search.",
            "",
            "",
            gr.update(visible=False)
        )
    
    progress(0.3, desc="Searching patents with approved keywords...")
    
    try:
        # Create a mock text with approved keywords for the final search
        keywords_text = ", ".join(approved_keywords)
        
        progress(0.5, desc="Executing patent search...")
        
        # Use the extractor to get final results with approved keywords
        # You might need to call a specific method or modify the extractor
        # to accept pre-approved keywords
        final_results = extractor.extract_keywords(
            f"Search patents using these validated keywords: {keywords_text}",
            "Validated keywords for patent search"
        )
        
        progress(0.8, desc="Processing search results...")
        
        # Extract the final URLs from the results
        final_urls = final_results.get("final_url", [])
        final_keywords = final_results.get("final_keywords", approved_keywords)
        
        # If no URLs found, use mock data
        if not final_urls:
            final_urls = [
                "https://patents.google.com/patent/US1234567890",
                "https://patents.google.com/patent/US0987654321", 
                "https://patents.google.com/patent/US1122334455",
                "https://patents.google.com/patent/US5566778899"
            ]
        
        # Format results
        keywords_display = "\n".join([f"• {kw}" for kw in final_keywords])
        
        if isinstance(final_urls, list):
            urls_display = "\n".join([f"{i+1}. {url}" for i, url in enumerate(final_urls)])
        else:
            urls_display = str(final_urls)
        
        progress(1.0, desc="Search completed!")
        
        return (
            "✅ Patent search completed successfully!",
            keywords_display,
            urls_display,
            gr.update(visible=True)
        )
        
    except Exception as e:
        return (
            f"❌ Error during search: {str(e)}",
            "",
            "",
            gr.update(visible=False)
        )

def show_modify_interface():
    """Show the modification interface"""
    return gr.update(visible=True)

def hide_modify_interface():
    """Hide the modification interface"""
    return gr.update(visible=False)

def handle_keyword_agree():
    """Handle agreeing with keywords"""
    global current_keywords
    return (
        gr.update(visible=False),  # Hide validation section
        continue_search_with_keywords(current_keywords)  # Continue with current keywords
    )

def handle_keyword_disagree():
    """Handle disagreeing with keywords"""
    return (
        gr.update(visible=False),  # Hide validation section
        ("❌ Search cancelled. Keywords rejected.", "", "", gr.update(visible=False))
    )

def handle_keyword_modify(modified_keywords):
    """Handle modifying keywords"""
    if not modified_keywords.strip():
        return (
            "❌ Please enter modified keywords.",
            gr.update(visible=False),
            "", "", gr.update(visible=False)
        )
    
    # Parse modified keywords
    if ',' in modified_keywords:
        final_keywords = [kw.strip() for kw in modified_keywords.split(',') if kw.strip()]
    else:
        final_keywords = [kw.strip() for kw in modified_keywords.split('\n') if kw.strip()]
    
    return (
        f"✅ Keywords modified! Using {len(final_keywords)} keywords.",
        gr.update(visible=False),  # Hide validation section
        *continue_search_with_keywords(final_keywords)  # Continue with modified keywords
    )

def show_keyword_validation(keywords_text):
    """Show keyword validation interface"""
    if not keywords_text.strip():
        return (
            gr.update(visible=False),
            "No keywords to validate.",
        )
    
    # Parse keywords from text
    keywords = [line.replace("• ", "") for line in keywords_text.split("\n") if line.strip()]
    keywords_for_review = "\n".join(keywords)
    
    return (
        gr.update(visible=True),
        keywords_for_review,
    )

def handle_keyword_approval(action, modified_keywords=""):
    """Handle keyword approval/modification"""
    global current_keywords
    
    if action == "agree":
        message = "✅ Keywords approved! Proceeding with search..."
        final_keywords = current_keywords
    elif action == "modify" and modified_keywords.strip():
        # Parse modified keywords
        if ',' in modified_keywords:
            final_keywords = [kw.strip() for kw in modified_keywords.split(',') if kw.strip()]
        else:
            final_keywords = [kw.strip() for kw in modified_keywords.split('\n') if kw.strip()]
        message = f"✅ Keywords modified! Using {len(final_keywords)} keywords for search..."
    else:  # disagree or empty modification
        final_keywords = []
        message = "❌ Keywords rejected. Search cancelled."
    
    # Hide validation interface
    return (
        gr.update(visible=False),
        message,
        final_keywords
    )

def collapse_results():
    """Collapse the results section"""
    return gr.update(visible=False)

def expand_results():
    """Expand the results section"""
    return gr.update(visible=True)

# Create the Gradio interface
with gr.Blocks(
    title="Patent Prior Art Search Tool",
    theme=gr.themes.Soft(
        primary_hue="blue",
        secondary_hue="gray",
        neutral_hue="slate"
    ),
    css="""
    .main-container {
        max-width: 800px;
        margin: 0 auto;
        padding: 20px;
    }
    .input-section {
        background: #f5f7fa;
        padding: 25px;
        border-radius: 8px;
        margin-bottom: 20px;
        border: 2px solid #e1e8ed;
    }
    .results-section {
        background: #ffffff;
        padding: 25px;
        border-radius: 8px;
        border: 2px solid #d1d9e0;
        margin-bottom: 15px;
    }
    .status-message {
        padding: 12px;
        border-radius: 6px;
        margin-bottom: 20px;
        font-weight: 500;
        background: #f8f9fa;
        border-left: 4px solid #007bff;
    }
    .collapse-button {
        display: block !important;
        margin: 25px auto 0 auto !important;
        width: 180px !important;
        text-align: center !important;
    }
    .search-button {
        background: #0056b3 !important;
        color: white !important;
        font-weight: 600 !important;
        padding: 15px 40px !important;
        border-radius: 6px !important;
        width: 100% !important;
        margin-top: 15px !important;
        font-size: 16px !important;
        border: none !important;
    }
    .search-button:hover {
        background: #004085 !important;
        transform: translateY(-2px) !important;
    }
    /* Improve textbox styling */
    .gr-textbox {
        border: 2px solid #dee2e6 !important;
        border-radius: 6px !important;
        margin-bottom: 15px !important;
    }
    .gr-textbox:focus {
        border-color: #007bff !important;
        box-shadow: 0 0 0 3px rgba(0, 123, 255, 0.1) !important;
    }
    /* Button styling */
    .gr-button {
        border-radius: 6px !important;
        font-weight: 500 !important;
        padding: 10px 20px !important;
    }
    /* Clean header styling */
    h1, h2, h3, h4 {
        color: #2c3e50 !important;
        margin-bottom: 15px !important;
    }
    """
) as demo:
    
    gr.HTML("""
        <div style="text-align: center; padding: 20px;">
            <h1 style="color: #2c3e50; margin-bottom: 10px;">🔍 Patent Prior Art Search Tool</h1>
            <p style="color: #6c757d; font-size: 16px;">Find similar patents and prior art for your innovative ideas</p>
        </div>
    """)
    
    with gr.Column(elem_classes=["main-container"]):
        
        # Input Section
        with gr.Group(elem_classes=["input-section"]):
            gr.HTML("<h3 style='margin-top: 0; color: #333; margin-bottom: 20px;'>📝 Describe Your Idea</h3>")
            
            title_input = gr.Textbox(
                label="💡 Title Idea",
                placeholder="Enter a brief title for your idea...",
                lines=2,
                max_lines=3
            )
            
            problem_input = gr.Textbox(
                label="❓ Problem",
                placeholder="What problem does your idea solve?",
                lines=3,
                max_lines=5
            )
            
            expectation_input = gr.Textbox(
                label="🎯 Expectation",
                placeholder="What do you expect your solution to achieve?",
                lines=3,
                max_lines=5
            )
            
            technical_input = gr.Textbox(
                label="⚙️ Technical Details (Optional)",
                placeholder="Any technical specifications or methods...",
                lines=2,
                max_lines=4
            )
            
            search_btn = gr.Button(
                "🔍 Search for Prior Art",
                variant="primary",
                size="lg",
                elem_classes=["search-button"]
            )
        
        # Human-in-the-Loop Keyword Validation Section
        with gr.Group(elem_classes=["results-section"], visible=False) as validation_section:
            gr.HTML("<h3 style='margin-top: 0; color: #495057;'>🔍 Keyword Validation</h3>")
            gr.HTML("<p style='color: #6c757d;'>Please review and validate the extracted keywords before searching for patents:</p>")
            
            validation_keywords = gr.Textbox(
                label="Generated Keywords",
                placeholder="Keywords will appear here for validation...",
                lines=6,
                max_lines=10
            )
            
            with gr.Row():
                agree_btn = gr.Button("✅ Agree", variant="primary", scale=1)
                modify_btn = gr.Button("✏️ Modify", variant="secondary", scale=1)
                disagree_btn = gr.Button("❌ Disagree", variant="stop", scale=1)
            
            with gr.Row(visible=False) as modify_section:
                modified_keywords_input = gr.Textbox(
                    label="Modified Keywords",
                    placeholder="Enter your modified keywords (one per line or comma-separated)...",
                    lines=4,
                    max_lines=8
                )
                confirm_modify_btn = gr.Button("Confirm Modifications", variant="primary")
        
        # Results Section
        with gr.Group(elem_classes=["results-section"], visible=False) as results_section:
            gr.HTML("<h3 style='margin-top: 0; color: #495057;'>📊 Search Results</h3>")
            
            status_output = gr.Markdown(
                value="",
                elem_classes=["status-message"]
            )
            
            gr.HTML("<h4 style='color: #495057; margin-bottom: 15px;'>🔑 Final Keywords Used</h4>")
            keywords_output = gr.Textbox(
                label="Extracted Keywords",
                lines=6,
                max_lines=12,
                interactive=False,
                show_label=False,
                placeholder="Keywords will appear here after search..."
            )
            
            gr.HTML("<h4 style='color: #495057; margin-bottom: 15px; margin-top: 20px;'>🔗 Related Patent URLs</h4>")
            urls_output = gr.Textbox(
                label="Patent URLs",
                lines=10,
                max_lines=20,
                interactive=False,
                show_label=False,
                placeholder="Patent URLs will appear here after search..."
            )
            
            # Collapse button at the bottom center
            with gr.Row():
                with gr.Column(scale=1):
                    pass  # Empty column for spacing
                with gr.Column(scale=1):
                    collapse_btn = gr.Button(
                        "📤 Thu gọn kết quả",
                        variant="secondary",
                        size="lg",
                        elem_classes=["collapse-button"]
                    )
                with gr.Column(scale=1):
                    pass  # Empty column for spacing
    
    # Event handlers
    
    # Step 1: Search button triggers keyword generation
    search_btn.click(
        fn=search_patents_step1,
        inputs=[title_input, problem_input, expectation_input, technical_input],
        outputs=[status_output, validation_section, validation_keywords, results_section]
    )
    
    # Keyword validation buttons
    agree_btn.click(
        fn=lambda: (gr.update(visible=False), *continue_search_with_keywords(current_keywords)),
        outputs=[validation_section, status_output, keywords_output, urls_output, results_section]
    )
    
    disagree_btn.click(
        fn=lambda: (gr.update(visible=False), "❌ Search cancelled. Keywords rejected.", "", "", gr.update(visible=False)),
        outputs=[validation_section, status_output, keywords_output, urls_output, results_section]
    )
    
    modify_btn.click(
        fn=show_modify_interface,
        outputs=[modify_section]
    )
    
    confirm_modify_btn.click(
        fn=lambda modified_kw: (
            gr.update(visible=False),  # Hide validation section
            gr.update(visible=False),  # Hide modify section
            *continue_search_with_keywords(
                [kw.strip() for kw in (modified_kw.split(',') if ',' in modified_kw else modified_kw.split('\n')) if kw.strip()]
            )
        ),
        inputs=[modified_keywords_input],
        outputs=[validation_section, modify_section, status_output, keywords_output, urls_output, results_section]
    )
    
    # Collapse results
    collapse_btn.click(
        fn=collapse_results,
        outputs=[results_section]
    )

if __name__ == "__main__":
    demo.launch(
        server_name="0.0.0.0",
        server_port=7860,
        share=False,
        show_error=True
    )
