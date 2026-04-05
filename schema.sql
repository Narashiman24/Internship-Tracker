-- Internship Tracker — Database Schema
-- Run once to initialize the database:
--   mysql -u root -p < schema.sql

CREATE DATABASE IF NOT EXISTS internship_tracker;
USE internship_tracker;

CREATE TABLE IF NOT EXISTS Users (
    User_ID   INT AUTO_INCREMENT PRIMARY KEY,
    Name      VARCHAR(100)        NOT NULL,
    Email     VARCHAR(150) UNIQUE NOT NULL,
    Password  VARCHAR(255)        NOT NULL,
    Major     VARCHAR(100),
    Year      VARCHAR(20)
);

CREATE TABLE IF NOT EXISTS Companies (
    Company_ID INT AUTO_INCREMENT PRIMARY KEY,
    Name       VARCHAR(150) UNIQUE NOT NULL,
    Website    VARCHAR(255),
    Industry   VARCHAR(100)
);

CREATE TABLE IF NOT EXISTS Internships (
    Internship_ID INT AUTO_INCREMENT PRIMARY KEY,
    Title         VARCHAR(150) NOT NULL,
    Description   TEXT,
    Deadline      DATE,
    Company_ID    INT,
    FOREIGN KEY (Company_ID) REFERENCES Companies(Company_ID)
);

CREATE TABLE IF NOT EXISTS Applications (
    Application_ID INT AUTO_INCREMENT PRIMARY KEY,
    User_ID        INT          NOT NULL,
    Internship_ID  INT          NOT NULL,
    Status         ENUM('applied', 'interview', 'offer', 'rejected') DEFAULT 'applied',
    Date_Applied   DATE         NOT NULL,
    Resume_Score   DECIMAL(5,1) DEFAULT 0,
    FOREIGN KEY (User_ID)       REFERENCES Users(User_ID),
    FOREIGN KEY (Internship_ID) REFERENCES Internships(Internship_ID)
);
