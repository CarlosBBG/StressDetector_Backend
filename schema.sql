# Esquema base para la API de StressDetector.
# Mantiene usuarios, credenciales y mediciones separadas por responsabilidad.

CREATE DATABASE IF NOT EXISTS stress_detector
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

USE stress_detector;

# Datos principales del usuario. Las credenciales se guardan aparte.
CREATE TABLE users (
    id               INT          NOT NULL AUTO_INCREMENT,
    cedula           CHAR(10)     NOT NULL,
    nombre           VARCHAR(100) NOT NULL,
    apellido         VARCHAR(100) NOT NULL,
    fecha_nacimiento DATE         NULL,
    created_at       DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    UNIQUE KEY uk_cedula (cedula),
    CONSTRAINT chk_cedula CHECK (cedula REGEXP '^[0-9]{10}$')
);

# Credenciales de acceso y controles de bloqueo por intentos fallidos.
CREATE TABLE user_credentials (
    user_id         INT         NOT NULL,
    password_hash   VARCHAR(60) NOT NULL,
    last_login      DATETIME    NULL,
    failed_attempts TINYINT     NOT NULL DEFAULT 0,
    locked_until    DATETIME    NULL,
    PRIMARY KEY (user_id),
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

# Resumen estadístico de cada análisis de estrés guardado por usuario.
CREATE TABLE measurements (
    id                  INT           NOT NULL AUTO_INCREMENT,
    user_id             INT           NOT NULL,
    timestamp           DATETIME      NOT NULL DEFAULT CURRENT_TIMESTAMP,
    file_name           VARCHAR(255)  NULL,
    probability         FLOAT         NOT NULL,
    probability_median  FLOAT         NOT NULL,
    probability_min     FLOAT         NOT NULL,
    probability_max     FLOAT         NOT NULL,
    probability_std     FLOAT         NOT NULL,
    label               VARCHAR(10)   NOT NULL,
    is_stressed         TINYINT(1)    NOT NULL,
    stress_level        VARCHAR(20)   NOT NULL,
    stress_pattern      VARCHAR(50)   NULL,
    total_windows       INT           NOT NULL,
    stressed_windows    INT           NOT NULL,
    stress_percentage   FLOAT         NOT NULL,
    windows_rejected    INT           NOT NULL DEFAULT 0,
    duplicates_detected INT           NOT NULL DEFAULT 0,
    segments_used       INT           NOT NULL,
    total_duration_s    FLOAT         NOT NULL,
    processing_time_ms  BIGINT        NOT NULL,
    quality_score       FLOAT         NOT NULL,
    hr_bpm              FLOAT         NULL,
    hr_ecg_bpm          FLOAT         NULL,
    hr_bvp_bpm          FLOAT         NULL,
    rmssd               FLOAT         NULL,
    sdnn                FLOAT         NULL,
    pnn50               FLOAT         NULL,
    num_peaks_ecg       INT           NULL,
    num_peaks_bvp       INT           NULL,
    PRIMARY KEY (id),
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    INDEX idx_user_time (user_id, timestamp DESC)
);

# Resultados por ventana asociados a una medición.
CREATE TABLE window_results (
    id              INT        NOT NULL AUTO_INCREMENT,
    measurement_id  INT        NOT NULL,
    segment_id      INT        NOT NULL,
    window_index    INT        NOT NULL,
    start_s         FLOAT      NOT NULL,
    probability     FLOAT      NOT NULL,
    is_stressed     TINYINT(1) NOT NULL,
    PRIMARY KEY (id),
    FOREIGN KEY (measurement_id) REFERENCES measurements(id) ON DELETE CASCADE,
    INDEX idx_measurement (measurement_id)
);
