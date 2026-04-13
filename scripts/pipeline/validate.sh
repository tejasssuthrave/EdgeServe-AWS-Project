#!/bin/bash
for file in /processing_queue/*; do
  if [[ "$file" == *.tar.gz ]]; then
    mv "$file" /processed_output/
    echo "[$(date)] APPROVED: $file" >> /system_logs/pipeline.log
  else
    echo "[$(date)] REJECTED: $file" >> /system_logs/pipeline.log
    # File stays in /processing_queue
  fi
done
