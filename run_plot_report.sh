#!/bin/bash

set -e

# PRMON Plotting Wrapper for Report
# Kullanim: ./run_plot_report.sh [DATA_FILE] [OUTPUT_NAME_PREFIX] [TITLE]

INPUT_FILE=$1
OUTPUT_PREFIX=$2
PLOT_TITLE=$3
ROOT_DIR="$(cd "$(dirname "$0")" && pwd)"
PYTHON_BIN="$ROOT_DIR/env/bin/python"

if [ -z "$INPUT_FILE" ]; then
    echo "Kullanim: ./run_plot_report.sh [DATA_FILE] [OUTPUT_NAME_PREFIX] [TITLE]"
    echo "Ornek: ./run_plot_report.sh prmon.txt my_test 'GPU Stress Test'"
    exit 1
fi

PRMON_PLOT_SCRIPT="/home/eyup/repos/hsf/prmon/package/scripts/prmon_plot.py"
OUTPUT_DIR="${OUTPUT_PREFIX}_plots"
BASE_OUTPUT_NAME="$(basename "$OUTPUT_PREFIX")"

mkdir -p "$OUTPUT_DIR"

if [ ! -x "$PYTHON_BIN" ]; then
    echo "ERROR: Python not found in virtualenv: $PYTHON_BIN"
    exit 1
fi

if [ ! -f "$PRMON_PLOT_SCRIPT" ]; then
    echo "ERROR: prmon_plot.py not found: $PRMON_PLOT_SCRIPT"
    exit 1
fi

echo "📊 Drawing plots: $INPUT_FILE -> $OUTPUT_DIR"

# 1. Memory Plot (vmem, pss, rss, swap)
"$PYTHON_BIN" "$PRMON_PLOT_SCRIPT" \
    --input "$INPUT_FILE" \
    --output "${OUTPUT_DIR}/${BASE_OUTPUT_NAME}_memory" \
    --xvar wtime \
    --yvar vmem,pss,rss,swap \
    --yunit MB

# 2. CPU/GPU Utilization (utime, stime, wall time diffs)
# --diff kullanarak turev aliyoruz (CPU kullanimi icin)
"$PYTHON_BIN" "$PRMON_PLOT_SCRIPT" \
    --input "$INPUT_FILE" \
    --output "${OUTPUT_DIR}/${BASE_OUTPUT_NAME}_cpu_util" \
    --xvar wtime \
    --yvar utime,stime \
    --diff

# 3. GPU Specific Metrics (Eger GPU verisi varsa)
# Dosya icinde 'ngpus' veya 'gpufbmem' var mi diye basitce bakabiliriz, ama simdilik direkt deneyelim
if grep -q "gpufbmem" "$INPUT_FILE"; then
    "$PYTHON_BIN" "$PRMON_PLOT_SCRIPT" \
        --input "$INPUT_FILE" \
        --output "${OUTPUT_DIR}/${BASE_OUTPUT_NAME}_gpu_mem" \
        --xvar wtime \
        --yvar gpufbmem \
        --yunit MB

    "$PYTHON_BIN" "$PRMON_PLOT_SCRIPT" \
        --input "$INPUT_FILE" \
        --output "${OUTPUT_DIR}/${BASE_OUTPUT_NAME}_gpu_util" \
        --xvar wtime \
        --yvar gpusmpct,gpumempct
fi

    echo "✅ Plots created in: ${OUTPUT_DIR}"
