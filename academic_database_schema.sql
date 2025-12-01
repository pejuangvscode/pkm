-- ===============================
-- ACADEMIC ATTENDANCE DATABASE SCHEMA
-- ===============================
-- Database untuk sistem presensi akademik/kampus
-- Menggunakan PostgreSQL

-- ===============================
-- USERS TABLE
-- ===============================
CREATE TABLE users (
    user_id VARCHAR(50) PRIMARY KEY,
    full_name VARCHAR(100) NOT NULL,
    nim VARCHAR(20) UNIQUE NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    role VARCHAR(20) DEFAULT 'student',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Function untuk auto-update updated_at
CREATE OR REPLACE FUNCTION update_timestamp()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Trigger auto-update timestamp
CREATE TRIGGER trigger_update_users
BEFORE UPDATE ON users
FOR EACH ROW
EXECUTE FUNCTION update_timestamp();

-- ===============================
-- COURSES TABLE
-- ===============================
CREATE TABLE courses (
    course_id SERIAL PRIMARY KEY,
    course_code VARCHAR(20) UNIQUE NOT NULL,
    course_name VARCHAR(100) NOT NULL,
    lecturer_id VARCHAR(50) NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TRIGGER trigger_update_courses
BEFORE UPDATE ON courses
FOR EACH ROW
EXECUTE FUNCTION update_timestamp();

-- ===============================
-- SCHEDULES TABLE
-- ===============================
CREATE TABLE schedules (
    schedule_id SERIAL PRIMARY KEY,
    course_id INT NOT NULL REFERENCES courses(course_id) ON DELETE CASCADE,
    day VARCHAR(10) NOT NULL,  -- Contoh: 'Monday', 'Tuesday', dst
    start_time TIME NOT NULL,
    end_time TIME NOT NULL,
    room VARCHAR(50),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TRIGGER trigger_update_schedules
BEFORE UPDATE ON schedules
FOR EACH ROW
EXECUTE FUNCTION update_timestamp();

-- ===============================
-- ENROLLMENTS TABLE
-- ===============================
CREATE TABLE enrollments (
    enrollment_id SERIAL PRIMARY KEY,
    user_id VARCHAR(50) NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
    course_id INT NOT NULL REFERENCES courses(course_id) ON DELETE CASCADE,
    enrolled_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE (user_id, course_id)
);

-- ===============================
-- ATTENDANCES TABLE
-- ===============================
CREATE TABLE attendances (
    attendance_id SERIAL PRIMARY KEY,
    enrollment_id INT NOT NULL REFERENCES enrollments(enrollment_id) ON DELETE CASCADE,
    schedule_id INT NOT NULL REFERENCES schedules(schedule_id) ON DELETE CASCADE,
    attendance_date DATE NOT NULL,
    status VARCHAR(20) CHECK (status IN ('present', 'late', 'absent')),
    recorded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE (enrollment_id, schedule_id, attendance_date)
);

-- ===============================
-- INDEXES untuk Performance
-- ===============================
CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_nim ON users(nim);
CREATE INDEX idx_courses_code ON courses(course_code);
CREATE INDEX idx_schedules_day ON schedules(day);
CREATE INDEX idx_enrollments_user ON enrollments(user_id);
CREATE INDEX idx_enrollments_course ON enrollments(course_id);
CREATE INDEX idx_attendances_date ON attendances(attendance_date);
CREATE INDEX idx_attendances_enrollment ON attendances(enrollment_id);

-- ===============================
-- SAMPLE DATA (Optional - untuk testing)
-- ===============================

-- Insert sample lecturer
INSERT INTO users (user_id, full_name, nim, email, password_hash, role) VALUES
('LEC001', 'Dr. John Doe', 'LEC001', 'john.doe@university.ac.id', '$2b$12$dummy_hash', 'lecturer');

-- Insert sample students
INSERT INTO users (user_id, full_name, nim, email, password_hash, role) VALUES
('STU001', 'fil', '2024001', 'fil@student.ac.id', '$2b$12$dummy_hash', 'student'),
('STU002', 'Alice Smith', '2024002', 'alice@student.ac.id', '$2b$12$dummy_hash', 'student'),
('STU003', 'Bob Johnson', '2024003', 'bob@student.ac.id', '$2b$12$dummy_hash', 'student');

-- Insert sample course
INSERT INTO courses (course_code, course_name, lecturer_id) VALUES
('CS101', 'Introduction to Computer Science', 'LEC001'),
('CS102', 'Data Structures', 'LEC001');

-- Insert sample schedules
INSERT INTO schedules (course_id, day, start_time, end_time, room) VALUES
(1, 'Monday', '08:00:00', '10:00:00', 'Room A101'),
(1, 'Wednesday', '08:00:00', '10:00:00', 'Room A101'),
(2, 'Tuesday', '10:00:00', '12:00:00', 'Room A202'),
(2, 'Thursday', '10:00:00', '12:00:00', 'Room A202');

-- Insert sample enrollments
INSERT INTO enrollments (user_id, course_id) VALUES
('STU001', 1),  -- fil enrolled in CS101
('STU001', 2),  -- fil enrolled in CS102
('STU002', 1),  -- Alice enrolled in CS101
('STU003', 2);  -- Bob enrolled in CS102

-- ===============================
-- VIEWS untuk Reporting (Optional)
-- ===============================

-- View untuk melihat attendance summary per course
CREATE OR REPLACE VIEW v_attendance_summary AS
SELECT 
    c.course_code,
    c.course_name,
    u.full_name as student_name,
    u.nim,
    COUNT(CASE WHEN a.status = 'present' THEN 1 END) as present_count,
    COUNT(CASE WHEN a.status = 'late' THEN 1 END) as late_count,
    COUNT(CASE WHEN a.status = 'absent' THEN 1 END) as absent_count,
    COUNT(*) as total_sessions
FROM enrollments e
JOIN users u ON e.user_id = u.user_id
JOIN courses c ON e.course_id = c.course_id
LEFT JOIN attendances a ON e.enrollment_id = a.enrollment_id
GROUP BY c.course_code, c.course_name, u.full_name, u.nim
ORDER BY c.course_code, u.full_name;

-- View untuk melihat schedule hari ini
CREATE OR REPLACE VIEW v_today_schedule AS
SELECT 
    s.schedule_id,
    c.course_code,
    c.course_name,
    u.full_name as lecturer_name,
    s.day,
    s.start_time,
    s.end_time,
    s.room
FROM schedules s
JOIN courses c ON s.course_id = c.course_id
JOIN users u ON c.lecturer_id = u.user_id
WHERE s.day = TO_CHAR(CURRENT_DATE, 'Day')
ORDER BY s.start_time;

-- ===============================
-- FUNCTIONS untuk Business Logic
-- ===============================

-- Function untuk mendapatkan attendance rate
CREATE OR REPLACE FUNCTION get_attendance_rate(
    p_user_id VARCHAR(50),
    p_course_id INT
)
RETURNS NUMERIC AS $$
DECLARE
    total_sessions INT;
    attended_sessions INT;
BEGIN
    SELECT COUNT(*) INTO total_sessions
    FROM attendances a
    JOIN enrollments e ON a.enrollment_id = e.enrollment_id
    WHERE e.user_id = p_user_id AND e.course_id = p_course_id;
    
    SELECT COUNT(*) INTO attended_sessions
    FROM attendances a
    JOIN enrollments e ON a.enrollment_id = e.enrollment_id
    WHERE e.user_id = p_user_id 
      AND e.course_id = p_course_id 
      AND a.status IN ('present', 'late');
    
    IF total_sessions = 0 THEN
        RETURN 0;
    END IF;
    
    RETURN (attended_sessions::NUMERIC / total_sessions::NUMERIC) * 100;
END;
$$ LANGUAGE plpgsql;

-- ===============================
-- SETUP COMPLETE
-- ===============================
-- Database schema untuk sistem presensi akademik telah dibuat
-- Silakan jalankan script ini di PostgreSQL atau Supabase SQL Editor
