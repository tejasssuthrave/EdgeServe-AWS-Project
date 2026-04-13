#!/bin/bash
mv /ingest_raw/* /processing_queue/ 2>/dev/null
echo "[$(date)] RAW→QUEUE sync done" >> /system_logs/pipeline.log
