import sys
import os
from autodata.orchestrator import process_document
from autodata.storage import read_markdown_file

def main():
    use_fixtures = "--test" in sys.argv
    bypass_qv = "--bypass-qv" in sys.argv  # Skip Quality Verifier for quick testing
    
    # Simple CLI args parsing
    doc_paths = []
    for i, arg in enumerate(sys.argv):
        if arg == "--doc" and i + 1 < len(sys.argv):
            doc_paths.append(sys.argv[i+1])
            
    if use_fixtures and not doc_paths:
        print("Running Test mode with Fixtures...")
        from autodata.agents import TEST_FIXTURES
        process_document("test_fixture_doc", TEST_FIXTURES["context"], use_fixtures=True)
        return
        
    if not doc_paths:
        print("Usage: python main.py [--test] [--bypass-qv] --doc path/to/file.md")
        return
        
    for path in doc_paths:
        if not os.path.exists(path):
            print(f"[Error] File not found: {path}")
            continue
            
        doc_id = os.path.basename(path)
        context = read_markdown_file(path)
        process_document(doc_id, context, use_fixtures=use_fixtures, bypass_qv=bypass_qv)

if __name__ == "__main__":
    main()
