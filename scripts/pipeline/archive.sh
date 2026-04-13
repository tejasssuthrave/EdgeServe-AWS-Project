#!/bin/bash
tar -czf /archive_locked/archive_$(date +%F).tar.gz /ingest_raw/
echo "[$(date)] Archive done" >> /system_logs/pipeline.log
