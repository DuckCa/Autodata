import sys
import os
import glob
from autodata.orchestrator import process_document
from autodata.storage import read_markdown_file

def main():
    use_fixtures = "--test" in sys.argv
    bypass_qv = "--bypass-qv" in sys.argv  # Skip Quality Verifier for quick testing
    
    doc_paths = []
    
    # Simple CLI args parsing
    for i, arg in enumerate(sys.argv):
        # 1. Quét từng file lẻ
        if arg == "--doc" and i + 1 < len(sys.argv):
            doc_paths.append(sys.argv[i+1])
            
        # 2. THÊM MỚI: Quét toàn bộ file .md trong một thư mục
        if arg == "--dir" and i + 1 < len(sys.argv):
            dir_path = sys.argv[i+1]
            if os.path.isdir(dir_path):
                # Tìm tất cả file .md trong thư mục đó
                found_files = glob.glob(os.path.join(dir_path, "*.md"))
                doc_paths.extend(found_files)
            else:
                print(f"[Error] Directory not found: {dir_path}")

    # Lọc trùng lặp file (đề phòng truyền nhầm cả cờ --doc lẫn --dir)
    doc_paths = sorted(list(set(doc_paths)))

    if use_fixtures and not doc_paths:
        print("Running Test mode with Fixtures...")
        from autodata.agents import TEST_FIXTURES
        process_document("test_fixture_doc", TEST_FIXTURES["context"], use_fixtures=True)
        return
        
    if not doc_paths:
        print("Usage:")
        print("  Run single file: python main.py --doc path/to/file.md")
        print("  Run folder:      python main.py --dir path/to/folder")
        return
        
    print(f"[Info] Found {len(doc_paths)} documents to process.")
    
    # Chạy vòng lặp qua tất cả các file
    for index, path in enumerate(doc_paths, start=1):
        if not os.path.exists(path):
            print(f"[Error] File not found: {path}")
            continue
            
        doc_id = os.path.basename(path)
        print(f"\n==========================================================")
        print(f"📄 Processing Document {index}/{len(doc_paths)}: {doc_id}")
        print(f"==========================================================")
        
        context = read_markdown_file(path)
        process_document(doc_id, context, use_fixtures=use_fixtures, bypass_qv=bypass_qv)

    print("\n🎉 [Finished] All documents in the queue have been processed!")

if __name__ == "__main__":
    main()