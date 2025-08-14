# Patent Prior Art Search Tool

A sophisticated Gradio-based web interface for finding patent prior art using AI-powered keyword extraction and validation.

## Features

🔍 **Smart Keyword Extraction**: Uses CoreConceptExtractor to intelligently extract relevant keywords from your idea description

🤝 **Human-in-the-Loop Validation**: Review and modify extracted keywords before patent search

📊 **Beautiful Interface**: Clean, professional design with intuitive workflow

🎯 **Comprehensive Input**: Capture Title, Problem, Expectation, and Technical details

📈 **Progress Tracking**: Real-time progress indicators with loading animations

📤 **Collapsible Results**: Organized display with easy-to-use collapse functionality

## Installation

1. Install required dependencies:
```bash
pip install gradio
```

2. Ensure you have the `core_concept_extractor_cp` module available, or use the demo version with mock data.

## Usage

### Option 1: Run with Real CoreConceptExtractor
```bash
python patent_search_tool.py
```

### Option 2: Run Demo Version (with mock data)
```bash
python demo_run.py
```

### Access the Interface
Open your browser and navigate to: `http://localhost:7860`

## Interface Workflow

### Step 1: Describe Your Idea
Fill in the required fields:
- **💡 Title Idea**: Brief title for your innovation
- **❓ Problem**: What problem does your idea solve?
- **🎯 Expectation**: What do you expect your solution to achieve?
- **⚙️ Technical Details**: Optional technical specifications

### Step 2: Keyword Validation
After clicking "Search for Prior Art":
1. The system generates initial keywords from your description
2. Review the extracted keywords
3. Choose your action:
   - **✅ Agree**: Proceed with generated keywords
   - **✏️ Modify**: Edit keywords (supports comma or line-separated format)
   - **❌ Disagree**: Cancel the search

### Step 3: View Results
- **🔑 Keywords Found**: Final keywords used for the search
- **🔗 Related Patents**: URLs of similar patents found
- **📤 Collapse Results**: Minimize results section when done

## Technical Implementation

### Key Components

1. **CoreConceptExtractor Integration**: 
   - Calls `extractor.extract_keywords(text, tech)` 
   - Handles both keyword generation and patent search

2. **Human-in-the-Loop Process**:
   - Validates extracted keywords before patent search
   - Allows modification of keywords
   - Provides clear feedback on user choices

3. **Progressive Loading**:
   - Step-by-step progress indicators
   - Non-blocking interface during processing
   - Clear status messages

4. **Responsive Design**:
   - Clean, professional styling
   - Contrasting colors for easy readability
   - Mobile-friendly layout

### File Structure

```
├── patent_search_tool.py    # Main application
├── demo_run.py             # Demo runner with mock data
├── README.md               # This documentation
└── core_concept_extractor_cp.py  # Your existing extractor module
```

### CSS Customization

The interface uses custom CSS for:
- Professional color scheme (blue gradients)
- Smooth hover effects
- Proper spacing and typography
- Centered collapse button positioning

## Expected Input/Output Format

### CoreConceptExtractor Expected Format:
```python
results = extractor.extract_keywords(text, tech)
# Expected results structure:
{
    "initial_keywords": ["keyword1", "keyword2", ...],
    "final_keywords": ["keyword1", "keyword2", ...], 
    "final_url": ["url1", "url2", ...]
}
```

### Text Format Sent to Extractor:
```
Title Idea:
[User's title]

User Problem:
[User's problem description]

Expectation:
[User's expectation]
```

## Customization

### Modify Keyword Sources
Edit the `search_patents_step1()` function to change how initial keywords are extracted.

### Change UI Colors
Update the CSS section in the `gr.Blocks()` configuration to modify the color scheme.

### Add More Input Fields
Extend the input section with additional `gr.Textbox()` components as needed.

## Troubleshooting

### Import Error for CoreConceptExtractor
If you get an import error, use the demo version:
```bash
python demo_run.py
```

### Port Already in Use
Change the port in the launch configuration:
```python
demo.launch(server_port=7861)  # Use different port
```

### Keywords Not Appearing
Check that your CoreConceptExtractor returns the expected dictionary format with `initial_keywords` or `final_keywords` keys.

## Contributing

Feel free to extend the functionality by:
1. Adding more input validation
2. Improving the keyword extraction logic
3. Enhancing the UI design
4. Adding export functionality for results

## License

This tool is designed for research and development purposes. Ensure compliance with patent search service terms when using in production.
