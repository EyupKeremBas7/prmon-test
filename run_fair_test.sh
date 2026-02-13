#!/bin/bash

# USAGE: ./run_ultimate.sh [SCRIPT] [TAG] [DURATION]
# Example: ./run_ultimate.sh fork_cpu_gpu.py nvml_v1 30

SCRIPT_NAME=$1
TAG=$2
DURATION=$3  # <--- DURATION IS NOW TAKEN FROM THIS ARGUMENT
PRMON="/home/eyup/repos/hsf/prmon/build/package/prmon"
ROOT_DIR="$(cd "$(dirname "$0")" && pwd)"

if [ -z "$SCRIPT_NAME" ] || [ -z "$TAG" ] || [ -z "$DURATION" ]; then
    echo "❌ ERROR: Missing parameter!"
    echo "Usage: ./run_ultimate.sh [PYTHON_SCRIPT] [TAG] [DURATION_SEC]"
    echo "Example: ./run_ultimate.sh fork_cpu_gpu.py nvml_on 10"
    exit 1
fi

if [ ! -x "$PRMON" ]; then
    echo "❌ ERROR: prmon not found or not executable: $PRMON"
    exit 1
fi

# Resolve script path: absolute/relative/current-dir, then dummy/ and fork/
if [ -f "$SCRIPT_NAME" ]; then
    RESOLVED_SCRIPT="$SCRIPT_NAME"
elif [ -f "$ROOT_DIR/$SCRIPT_NAME" ]; then
    RESOLVED_SCRIPT="$ROOT_DIR/$SCRIPT_NAME"
elif [ -f "$ROOT_DIR/dummy/$SCRIPT_NAME" ]; then
    RESOLVED_SCRIPT="$ROOT_DIR/dummy/$SCRIPT_NAME"
elif [ -f "$ROOT_DIR/fork/$SCRIPT_NAME" ]; then
    RESOLVED_SCRIPT="$ROOT_DIR/fork/$SCRIPT_NAME"
else
    echo "❌ ERROR: Python script not found: $SCRIPT_NAME"
    echo "Tried:"
    echo "  - $SCRIPT_NAME"
    echo "  - $ROOT_DIR/$SCRIPT_NAME"
    echo "  - $ROOT_DIR/dummy/$SCRIPT_NAME"
    echo "  - $ROOT_DIR/fork/$SCRIPT_NAME"
    exit 1
fi

INTERVALS=(1)
BASE_NAME=$(basename "$RESOLVED_SCRIPT" .py)
RESULTS_ROOT="$ROOT_DIR/results/$TAG/$BASE_NAME"

mkdir -p "$RESULTS_ROOT"

echo "=================================================="
echo "🚀 TEST: $BASE_NAME | DURATION: ${DURATION}s | TAG: $TAG"
echo "=================================================="

for int in "${INTERVALS[@]}"; do
    echo ""
    echo "⏱️  Trying interval: ${int}s..."

    SAFE_INT=${int//./p}
    OUT_DIR="$RESULTS_ROOT/int_${SAFE_INT}s_dur_${DURATION}s"
    mkdir -p "$OUT_DIR"
    
    # --- FILE NAME NOW CONTAINS EXPLICIT INFO ---
    # Example: prmon_nvml_on_fork_cpu_gpu_Int0.1s_Dur30s.txt
    FILE_ID="prmon_${TAG}_${BASE_NAME}_Int${int}s_Dur${DURATION}s"
    
    $PRMON \
        --interval $int \
        --filename "${OUT_DIR}/${FILE_ID}.txt" \
        --json-summary "${OUT_DIR}/${FILE_ID}.json" \
        --log-filename "${OUT_DIR}/${FILE_ID}.log" \
        -- \
        python3 -u "$RESOLVED_SCRIPT" --duration $DURATION > /dev/null
        
    echo "✅ Files saved in: ${OUT_DIR}"
done

echo ""
echo "🏁 Test finished! Results root: ${RESULTS_ROOT}"