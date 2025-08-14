"""
Demo script to run the Patent Prior Art Search Tool
"""

# Create a mock CoreConceptExtractor for testing if the real one is not available
class MockCoreConceptExtractor:
    def __init__(self, model_name="mock", use_checkpointer=False):
        self.model_name = model_name
        self.use_checkpointer = use_checkpointer
    
    def extract_keywords(self, text, tech):
        """Mock implementation for testing"""
        import random
        
        # Simulate keyword extraction based on input
        mock_keywords = [
            "artificial intelligence",
            "machine learning",
            "natural language processing",
            "deep learning",
            "neural networks",
            "automation",
            "data processing",
            "algorithm optimization",
            "computer vision",
            "predictive analytics"
        ]
        
        # Randomly select some keywords
        selected_keywords = random.sample(mock_keywords, k=random.randint(4, 8))
        
        # Mock URLs
        mock_urls = [
            "https://patents.google.com/patent/US10123456789",
            "https://patents.google.com/patent/US10987654321",
            "https://patents.google.com/patent/US10456789123",
            "https://patents.google.com/patent/US10789123456"
        ]
        
        return {
            "initial_keywords": selected_keywords,
            "final_keywords": selected_keywords,
            "final_url": mock_urls
        }

# Replace the import in patent_search_tool.py temporarily for testing
try:
    from core_concept_extractor_cp import CoreConceptExtractor
    print("✅ Using real CoreConceptExtractor")
except ImportError:
    print("⚠️  Using MockCoreConceptExtractor for testing")
    CoreConceptExtractor = MockCoreConceptExtractor

# Import and run the tool
if __name__ == "__main__":
    # Replace the extractor in patent_search_tool with our mock if needed
    import patent_search_tool
    
    # Check if we need to use mock
    try:
        from core_concept_extractor_cp import CoreConceptExtractor as RealExtractor
    except ImportError:
        print("🔄 Replacing with mock extractor...")
        patent_search_tool.CoreConceptExtractor = MockCoreConceptExtractor
        patent_search_tool.extractor = MockCoreConceptExtractor(model_name="qwen3:4b-instruct", use_checkpointer=False)
    
    print("🚀 Starting Patent Prior Art Search Tool...")
    print("📍 Access the tool at: http://localhost:7860")
    
    # Launch the demo
    patent_search_tool.demo.launch(
        server_name="0.0.0.0",
        server_port=7860,
        share=False,
        show_error=True
    )
