#!/usr/bin/env bash
set -e
cd "$(dirname "$0")"

export PORT="${PORT:-22186}"

echo "=== Installing Python dependencies (including Whisper) ==="
pip install -r requirements.txt -q --timeout 300

echo "=== Starting Scaler Sales Agent on port $PORT ==="
streamlit run app.py \
    --server.port="$PORT" \
    --server.address="0.0.0.0" \
    --server.headless=true \
    --server.enableCORS=false \
    --server.enableXsrfProtection=false \
    --server.enableStaticServing=true \
    --browser.gatherUsageStats=false
