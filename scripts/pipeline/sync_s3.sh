#!/bin/bash
aws s3 sync /processed_output s3://edgeserve-processed-output-tejas/
echo "[$(date)] S3 sync done" >> /system_logs/pipeline.log
