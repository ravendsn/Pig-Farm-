-- ============================================================
--  database/schema.sql — DATABASE SCHEMA
--
--  This file defines the STRUCTURE of your database.
--  Think of each CREATE TABLE as a spreadsheet sheet.
--
--  SQLite reads this file and creates the tables automatically.
-- ============================================================


-- TABLE: farmers
-- Stores farmer account info (login credentials & farm name).
-- One row = one farmer account.
CREATE TABLE IF NOT EXISTS farmers (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,  -- unique ID auto-assigned
    username   TEXT    UNIQUE NOT NULL,            -- login name (must be unique)
    password   TEXT    NOT NULL,                   -- hashed password (never plain text)
    full_name  TEXT    NOT NULL,
    farm_name  TEXT    NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);


-- TABLE: pigs
-- Stores one row per pig. Links to farmers via farmer_id.
CREATE TABLE IF NOT EXISTS pigs (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    farmer_id  INTEGER NOT NULL,                   -- which farmer owns this pig
    tag_id     TEXT    NOT NULL,                   -- ear tag / physical ID
    name       TEXT,                               -- optional nickname
    breed      TEXT    NOT NULL,
    gender     TEXT    NOT NULL,                   -- 'Male' or 'Female'
    dob        DATE    NOT NULL,                   -- date of birth
    weight_kg  REAL    DEFAULT 0,                  -- current weight
    status     TEXT    DEFAULT 'Active',           -- Active / Pregnant / Sold / Deceased
    notes      TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (farmer_id) REFERENCES farmers(id)
    -- FOREIGN KEY means: farmer_id must match an existing id in the farmers table
);


-- TABLE: health_records
-- Each row is one health event for one pig (checkup, illness, etc.)
CREATE TABLE IF NOT EXISTS health_records (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    pig_id      INTEGER NOT NULL,
    event_type  TEXT    NOT NULL,   -- e.g. 'Checkup', 'Illness', 'Injury'
    event_date  DATE    NOT NULL,
    description TEXT,
    treatment   TEXT,
    vet_name    TEXT,
    notes       TEXT,
    created_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (pig_id) REFERENCES pigs(id) ON DELETE CASCADE
    -- ON DELETE CASCADE: if a pig is deleted, all its health records are also deleted
);


-- TABLE: vaccinations
-- Tracks each vaccine given or scheduled per pig.
CREATE TABLE IF NOT EXISTS vaccinations (
    id                INTEGER PRIMARY KEY AUTOINCREMENT,
    pig_id            INTEGER NOT NULL,
    vaccine_name      TEXT    NOT NULL,
    due_date          DATE    NOT NULL,
    administered_date DATE,               -- NULL if not yet given
    status            TEXT DEFAULT 'Pending',  -- 'Pending' or 'Done'
    notes             TEXT,
    FOREIGN KEY (pig_id) REFERENCES pigs(id) ON DELETE CASCADE
);


-- TABLE: breeding_records
-- Tracks mating, pregnancies, farrowing (giving birth), and weaning.
CREATE TABLE IF NOT EXISTS breeding_records (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    pig_id       INTEGER NOT NULL,
    event_date   DATE    NOT NULL,
    event_type   TEXT    NOT NULL,   -- 'Mating', 'Pregnancy Confirmed', 'Farrowing', 'Weaning'
    partner_tag  TEXT,               -- tag ID of the other pig
    litter_size  INTEGER DEFAULT 0,  -- number of piglets born
    notes        TEXT,
    FOREIGN KEY (pig_id) REFERENCES pigs(id) ON DELETE CASCADE
);


-- TABLE: weight_logs
-- Every time a farmer records a pig's weight, a new row is added here.
-- This lets us see how a pig grows over time.
CREATE TABLE IF NOT EXISTS weight_logs (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    pig_id      INTEGER NOT NULL,
    weight_kg   REAL    NOT NULL,
    recorded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (pig_id) REFERENCES pigs(id) ON DELETE CASCADE
);
