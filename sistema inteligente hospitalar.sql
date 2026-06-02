CREATE DATABASE IF NOT EXISTS smartcare_db
CHARACTER SET utf8mb4
COLLATE utf8mb4_unicode_ci;

USE smartcare_db;

CREATE TABLE users (
    Id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    role ENUM('admin', 'doctor', 'nurse') DEFAULT 'user',
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_username (username)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE patients (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    age INT NOT NULL CHECK (age >= 0 AND age <= 120),
    gender ENUM('M', 'F', 'Outro'),
    phone VARCHAR(20),
    address VARCHAR(200),
    created_at DATE,
    INDEX idx_name (name),
    INDEX idx_age (age)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE doctors (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    specialty VARCHAR(100),
    crm VARCHAR(20) UNIQUE NOT NULL,
    phone VARCHAR(20),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_specialty (specialty)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE triages (
    id INT AUTO_INCREMENT PRIMARY KEY,
    patient_id INT NOT NULL,
    symptoms TEXT,
    fever DECIMAL(4,1) NULL COMMENT 'Temperatura em °C',
    oxygen_sat INT NULL COMMENT 'Saturação O2 % (70-100)',
    systolic_bp INT NULL COMMENT 'Pressão sistólica',
    diastolic_bp INT NULL COMMENT 'Pressão diastólica',
    heart_rate INT NULL COMMENT 'Frequência cardíaca',
    pain_level INT NULL CHECK (pain_level BETWEEN 0 AND 10),
    priority ENUM('Emergência', 'Urgente', 'Normal') NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (patient_id) REFERENCES patients(id) ON DELETE CASCADE,
    INDEX idx_patient (patient_id),
    INDEX idx_priority (priority),
    INDEX idx_created (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE appointments (
    id INT AUTO_INCREMENT PRIMARY KEY,
    patient_id INT NOT NULL,
    doctor_id INT NOT NULL,
    date_time DATETIME NOT NULL,
    status ENUM('scheduled', 'completed', 'cancelled') DEFAULT 'scheduled',
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (patient_id) REFERENCES patients(id) ON DELETE CASCADE,
    FOREIGN KEY (doctor_id) REFERENCES doctors(id) ON DELETE CASCADE,
    INDEX idx_patient (patient_id),
    INDEX idx_doctor (doctor_id),
    INDEX idx_date (date_time),
    INDEX idx_status (status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE medical_records (
    id INT AUTO_INCREMENT PRIMARY KEY,
    patient_id INT NOT NULL,
    diagnosis VARCHAR(500),
    prescription TEXT,
    exams TEXT,
    notes TEXT,
    date DATETIME NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (patient_id) REFERENCES patients(id) ON DELETE CASCADE,
    INDEX idx_patient (patient_id),
    INDEX idx_date (date)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE ai_predictions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    input_data JSON NOT NULL,
    predicted_priority VARCHAR(20),
    confidence DECIMAL(5,2),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_created (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

INSERT INTO users (username, password_hash, role, is_active) VALUES
('admin', '$2b$12$KIXqYjRkJcQKxJqZQJxJ6eZQxJqZQxJqZQxJqZQxJqZQxJqZQxJq', 'admin', TRUE);

-- Médicos de exemplo
INSERT INTO doctors (name, specialty, crm, phone) VALUES
('Dr. João Silva', 'Cardiologia', 'CRM12345', '(11) 99999-1111'),
('Dra. Maria Santos', 'Pediatria', 'CRM12346', '(11) 99999-2222'),
('Dr. Pedro Costa', 'Clínico Geral', 'CRM12347', '(11) 99999-3333');

-- Pacientes de exemplo
INSERT INTO patients (name, age, gender, phone, address, created_at) VALUES
('Ana Oliveira', 34, 'F', '(11) 98888-1111', 'Rua A, 123', CURDATE()),
('Carlos Souza', 28, 'M', '(11) 98888-2222', 'Av B, 456', CURDATE()),
('Mariana Lima', 67, 'F', '(11) 98888-3333', 'Rua C, 789', CURDATE());


CREATE OR REPLACE VIEW vw_dashboard_daily AS
SELECT 
    DATE(created_at) AS data,
    COUNT(DISTINCT p.id) AS total_pacientes,
    COUNT(t.id) AS total_triagens,
    SUM(CASE WHEN t.priority = 'Emergência' THEN 1 ELSE 0 END) AS emergencias,
    SUM(CASE WHEN t.priority = 'Urgente' THEN 1 ELSE 0 END) AS urgentes,
    SUM(CASE WHEN t.priority = 'Normal' THEN 1 ELSE 0 END) AS normais
FROM patients p
LEFT JOIN triages t ON p.id = t.patient_id
GROUP BY DATE(created_at);

-- 2. View: Pacientes críticos ativos (últimas 24h)
CREATE OR REPLACE VIEW vw_critical_patients AS
SELECT 
    p.id, p.name, p.age, p.phone,
    t.priority, t.symptoms, t.created_at AS triagem_data
FROM patients p
INNER JOIN triages t ON p.id = t.patient_id
WHERE t.priority IN ('Emergência', 'Urgente')
AND t.created_at >= DATE_SUB(NOW(), INTERVAL 1 DAY)
ORDER BY t.priority DESC, t.created_at DESC;

-- 3. View: Estatísticas por médico
CREATE OR REPLACE VIEW vw_doctor_stats AS
SELECT 
    d.id, d.name, d.specialty,
    COUNT(a.id) AS total_consultas,
    SUM(CASE WHEN a.status = 'completed' THEN 1 ELSE 0 END) AS consultas_realizadas,
    SUM(CASE WHEN a.status = 'cancelled' THEN 1 ELSE 0 END) AS consultas_canceladas
FROM doctors d
LEFT JOIN appointments a ON d.id = a.doctor_id
GROUP BY d.id;


DELIMITER //
CREATE PROCEDURE sp_hospital_occupancy_report(IN data_referencia DATE)
BEGIN
    SELECT 
        'Pacientes ativos' AS indicador,
        COUNT(DISTINCT p.id) AS total
    FROM patients p
    WHERE p.created_at <= data_referencia;
    
    SELECT 
        priority,
        COUNT(*) AS quantidade,
        ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM triages WHERE DATE(created_at) = data_referencia), 2) AS percentual
    FROM triages
    WHERE DATE(created_at) = data_referencia
    GROUP BY priority;
END//
DELIMITER ;

-- Procedure: Inserir triagem com IA
DELIMITER //
CREATE PROCEDURE sp_insert_triage(
    IN p_patient_id INT,
    IN p_symptoms TEXT,
    IN p_fever DECIMAL(4,1),
    IN p_oxygen_sat INT,
    IN p_systolic_bp INT,
    IN p_diastolic_bp INT,
    IN p_heart_rate INT,
    IN p_pain_level INT,
    IN p_priority VARCHAR(20)
)
BEGIN
    INSERT INTO triages (patient_id, symptoms, fever, oxygen_sat, systolic_bp, 
                         diastolic_bp, heart_rate, pain_level, priority)
    VALUES (p_patient_id, p_symptoms, p_fever, p_oxygen_sat, p_systolic_bp,
            p_diastolic_bp, p_heart_rate, p_pain_level, p_priority);
    
    SELECT LAST_INSERT_ID() AS new_triage_id;
END//
DELIMITER ;

DELIMITER //
CREATE TRIGGER trg_critical_patient_log
AFTER INSERT ON triages
FOR EACH ROW
BEGIN
    IF NEW.priority IN ('Emergência', 'Urgente') THEN
        INSERT INTO ai_predictions (input_data, predicted_priority, confidence)
        VALUES (
            JSON_OBJECT('patient_id', NEW.patient_id, 'symptoms', NEW.symptoms),
            NEW.priority,
            0.95
        );
    END IF;
END//
DELIMITER ;

SELECT 
    CASE 
        WHEN age < 18 THEN '0-17'
        WHEN age BETWEEN 18 AND 40 THEN '18-40'
        WHEN age BETWEEN 41 AND 60 THEN '41-60'
        ELSE '60+'
    END AS faixa_etaria,
    COUNT(*) AS total
FROM patients
GROUP BY faixa_etaria;

-- 2. Média de sinais vitais por prioridade
SELECT 
    priority,
    AVG(fever) AS avg_fever,
    AVG(oxygen_sat) AS avg_oxygen,
    AVG(heart_rate) AS avg_hr
FROM triages
GROUP BY priority;

-- 3. Top 5 sintomas mais comuns (usando JSON/Texto)
SELECT 
    symptoms,
    COUNT(*) AS frequencia
FROM triages
GROUP BY symptoms
ORDER BY frequencia DESC
LIMIT 5;

-- 4. Pacientes com mais de 3 triagens
SELECT 
    p.name, COUNT(t.id) AS total_triagens
FROM patients p
INNER JOIN triages t ON p.id = t.patient_id
GROUP BY p.id
HAVING total_triagens > 3;

-- 5. Relatório mensal de atendimentos
SELECT 
    DATE_FORMAT(created_at, '%Y-%m') AS mes,
    COUNT(*) AS total_atendimentos,
    priority
FROM triages
WHERE created_at >= DATE_SUB(NOW(), INTERVAL 6 MONTH)
GROUP BY mes, priority
ORDER BY mes DESC, priority;


