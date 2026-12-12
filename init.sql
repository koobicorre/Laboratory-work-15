CREATE TABLE IF NOT EXISTS grades (
    id SERIAL PRIMARY KEY,
    name VARCHAR(150) NOT NULL,
    subject VARCHAR(100) NOT NULL,
    grade INTEGER NOT NULL CHECK (grade BETWEEN 0 AND 100)
);
INSERT INTO grades (name, subject, grade) VALUES ('Анна Иванова', 'DevOps', 92), ('Дана Ахметова', 'Базы данных', 87), ('Алексей Ким', 'Программирование', 95);
