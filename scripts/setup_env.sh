export OLLAMA_MAX_LOADED_MODELS=1

export OLLAMA_NUM_PARALLEL=1

echo "Vui lòng đảm bảo bạn chạy script này bằng lệnh: source scripts/setup_env.sh"
echo "Đã thiết lập OLLAMA_MAX_LOADED_MODELS=1 và OLLAMA_NUM_PARALLEL=1"

echo "Đang kiểm tra các model yêu cầu (qwen2.5:14b và llama3.2:1b)..."
ollama list | grep -E "qwen2.5|llama3.2"

echo "Thiết lập môi trường hoàn tất."
