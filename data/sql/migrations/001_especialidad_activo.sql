SET NAMES utf8mb4;
USE hospital_db;
-- Baja lógica de especialidades (spec 002). Las filas que ya existen
-- quedan con activo = 1 por el valor por defecto (RF-29). Se corre una vez.
ALTER TABLE especialidad
  ADD COLUMN activo TINYINT(1) DEFAULT '1' AFTER descripcion,
  ADD KEY idx_activo (activo);
