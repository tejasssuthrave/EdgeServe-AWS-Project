#!/bin/bash
mv /home/ftp/* /ingest_raw/ 2>/dev/null
echo "[$(date)] FTP→RAW sync done" >> /system_logs/pipeline.log
