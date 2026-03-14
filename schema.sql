-- MySQL Database Schema for Railway Management System
-- Database: Maypython
-- Table: traintble (as used in index.py)

CREATE DATABASE IF NOT EXISTS Maypython;
USE Maypython;

CREATE TABLE IF NOT EXISTS traintble (
    fno VARCHAR(10) PRIMARY KEY,
    tno VARCHAR(20) UNIQUE NOT NULL,
    tname VARCHAR(100) NOT NULL,
    destination VARCHAR(100) NOT NULL
);

-- Sample data
INSERT INTO traintble (fno, tno, tname, destination) VALUES
('1', '12345', 'Rajdhani Express', 'Delhi'),
('2', '67890', 'Shatabdi Express', 'Mumbai')
ON DUPLICATE KEY UPDATE
    tname = VALUES(tname),
    destination = VALUES(destination);

-- View to show all trains
CREATE VIEW train_view AS
SELECT * FROM traintble ORDER BY fno;

