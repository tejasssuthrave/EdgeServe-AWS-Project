# EdgeServe Architecture Notes

## VPC Layout
- VPC: EdgeServeVPC (10.0.0.0/16)
- Public-Subnet: 10.0.1.0/24 (ALB, Bastion, NAT)
- Private-App-Subnet: 10.0.2.0/24 (EC2, ASG, Lambda)
- Private-DB-Subnet: 10.0.3.0/24 (RDS)

## AWS Services
- EC2: Amazon Linux 2, Private-App-Subnet
- ALB: Internet-facing, Public-Subnet
- ASG: Min 2 / Max 5, CPU > 60% scale out
- S3: edgeserve-processed-output-tejas
- CloudFront: d307py3qnfp29g.cloudfront.net
- RDS: MySQL 8.0, edgeserve_db
- Lambda: EdgeServe-StatusFunction (Python 3.9)
- API Gateway: https://dlv4ch55fa.execute-api.us-west-1.amazonaws.com/prod

## Pipeline Flow
FTP Upload → /home/ftp → /ingest_raw → /processing_queue
→ validate (.tar.gz only) → /processed_output
→ S3 sync (daily 11PM) → CloudFront (signed URLs)
→ Lambda trigger → RDS distribution_records

## Security
- SG-ALB: HTTP 80 from 0.0.0.0/0
- SG-EC2: HTTP from SG-ALB, SSH from SG-Bastion
- SG-RDS: MySQL 3306 from SG-EC2 only
- LUKS encryption on /archive_locked
- FTP chroot to /home/ftp
