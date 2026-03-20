-- Motion Picture Database Schema
-- All table definitions with constraints and relationships

CREATE TABLE MotionPicture (
  id INT NOT NULL,
  NAME VARCHAR(255) NOT NULL,
  rating FLOAT CHECK (rating >= 0 AND rating <= 10),
  production VARCHAR(255),
  budget BIGINT CHECK (budget > 0),
  PRIMARY KEY (id)
);

CREATE TABLE Users (
  email VARCHAR(255) PRIMARY KEY,
  NAME VARCHAR(255) NOT NULL,
  age INT
);

CREATE TABLE Movie (
  mpid INT PRIMARY KEY,
  boxoffice_collection FLOAT CHECK (boxoffice_collection >= 0),
  FOREIGN KEY (mpid) REFERENCES MotionPicture(id) ON DELETE CASCADE
);

CREATE TABLE Series (
  mpid INT NOT NULL PRIMARY KEY,
  season_count INT CHECK (season_count > 0),
  FOREIGN KEY (mpid) REFERENCES MotionPicture(id) ON DELETE CASCADE
);

CREATE TABLE Likes (
  mpid INT NOT NULL,
  uemail VARCHAR(255) NOT NULL,
  PRIMARY KEY (mpid, uemail),
  FOREIGN KEY (mpid) REFERENCES MotionPicture(id) ON DELETE CASCADE,
  FOREIGN KEY (uemail) REFERENCES Users(email) ON DELETE CASCADE
);

CREATE TABLE People (
  id INT NOT NULL PRIMARY KEY,
  NAME VARCHAR(255) NOT NULL,
  nationality VARCHAR(255),
  dob DATE,
  gender CHAR(1)
);

CREATE TABLE Role (
  mpid INT NOT NULL,
  pid INT NOT NULL,
  role_name VARCHAR(255) NOT NULL,
  PRIMARY KEY (mpid, pid, role_name),
  FOREIGN KEY (mpid) REFERENCES MotionPicture(id) ON DELETE CASCADE,
  FOREIGN KEY (pid) REFERENCES People(id) ON DELETE CASCADE
);

CREATE TABLE Award (
  mpid INT NOT NULL,
  pid INT NOT NULL,
  award_name VARCHAR(255) NOT NULL,
  award_year INT NOT NULL,
  PRIMARY KEY (mpid, pid, award_name, award_year),
  FOREIGN KEY (mpid) REFERENCES MotionPicture(id) ON DELETE CASCADE,
  FOREIGN KEY (pid) REFERENCES People(id) ON DELETE CASCADE
);

CREATE TABLE Genre (
  mpid INT NOT NULL,
  genre_name VARCHAR(255) NOT NULL,
  PRIMARY KEY (mpid, genre_name),
  FOREIGN KEY (mpid) REFERENCES MotionPicture(id) ON DELETE CASCADE
);

CREATE TABLE Location (
  mpid INT NOT NULL,
  zip INT NOT NULL,
  city VARCHAR(255),
  country VARCHAR(255),
  PRIMARY KEY (mpid, zip),
  FOREIGN KEY (mpid) REFERENCES MotionPicture(id) ON DELETE CASCADE
);
