CREATE DATABASE IF NOT EXISTS edgeserve_db;
USE edgeserve_db;

CREATE TABLE ingestion_jobs (
  id INT AUTO_INCREMENT PRIMARY KEY,
  filename VARCHAR(255) NOT NULL,
  ingested_at DATETIME DEFAULT NOW(),
  status VARCHAR(50)
);

CREATE TABLE processing_status (
  id INT AUTO_INCREMENT PRIMARY KEY,
  job_id INT,
  validated_at DATETIME DEFAULT NOW(),
  result VARCHAR(50),
  FOREIGN KEY (job_id) REFERENCES ingestion_jobs(id)
);

CREATE TABLE distribution_records (
  id INT AUTO_INCREMENT PRIMARY KEY,
  s3_key VARCHAR(255),
  published_at DATETIME DEFAULT NOW(),
  cloudfront_url TEXT
);

INSERT INTO ingestion_jobs (filename, status) VALUES
('file1.tar.gz', 'ingested'),
('file2.tar.gz', 'ingested'),
('file3.tar.gz', 'failed');

INSERT INTO processing_status (job_id, result) VALUES
(1, 'approved'),
(2, 'approved'),
(3, 'rejected');

INSERT INTO distribution_records (s3_key, cloudfront_url) VALUES
('file1.tar.gz', 'https://d307py3qnfp29g.cloudfront.net/file1.tar.gz'),
('file2.tar.gz', 'https://d307py3qnfp29g.cloudfront.net/file2.tar.gz');
