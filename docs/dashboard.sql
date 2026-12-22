-- Для локальной БД с миграцией 001. Существующие результаты не меняем.
ALTER TABLE check_results ADD COLUMN IF NOT EXISTS check_id TEXT;
ALTER TABLE check_results ADD COLUMN IF NOT EXISTS status TEXT
    CHECK (status IN ('OK', 'FAIL', 'ERROR'));
