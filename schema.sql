CREATE TABLE IF NOT EXISTS users(id SERIAL PRIMARY KEY,name TEXT NOT NULL,email TEXT UNIQUE NOT NULL,password TEXT NOT NULL,role TEXT CHECK(role IN ('student','lecturer')),university TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS assignments(id SERIAL PRIMARY KEY,owner INTEGER REFERENCES users(id),title TEXT NOT NULL,instructions TEXT NOT NULL,points INTEGER NOT NULL CHECK(points>0),university TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS submissions(id SERIAL PRIMARY KEY,assignment INTEGER REFERENCES assignments(id) ON DELETE CASCADE,student INTEGER REFERENCES users(id),code TEXT NOT NULL,grade INTEGER CHECK(grade>=0),feedback TEXT DEFAULT '',UNIQUE(assignment,student));
ALTER TABLE assignments ADD COLUMN IF NOT EXISTS course TEXT NOT NULL DEFAULT 'Object-Oriented Programming';
ALTER TABLE assignments ADD COLUMN IF NOT EXISTS due_date DATE;
