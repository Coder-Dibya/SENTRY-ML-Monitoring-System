-- CREATE TABLE IF NOT EXISTS runs (
--   id INT AUTO_INCREMENT PRIMARY KEY,
--   scenario VARCHAR(20),
--   status VARCHAR(20),
--   broken_rules BOOLEAN,
--   drifted_columns INT,
--   outlier_percent DOUBLE,
--   confidence DOUBLE,
--   created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
-- );




CREATE TABLE IF NOT EXISTS results (
  id INT AUTO_INCREMENT PRIMARY KEY,
  dataset VARCHAR(100),
  summary VARCHAR(500),
  scenario VARCHAR(20),
  status VARCHAR(20),
  broken_rules BOOLEAN,
  drifted_columns INT,
  outlier_percent DOUBLE,
  confidence DOUBLE,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);