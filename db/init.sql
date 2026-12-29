-- Create genders table
CREATE TABLE IF NOT EXISTS genders (
    given_name VARCHAR(100) PRIMARY KEY,
    gender VARCHAR(10) NOT NULL
);

-- Load data from genders.csv 
LOAD DATA INFILE '/var/lib/mysql-files/genders.csv'
INTO TABLE genders
FIELDS TERMINATED BY ','
ENCLOSED BY '"'
LINES TERMINATED BY '\n'
IGNORE 1 LINES
(given_name, gender);