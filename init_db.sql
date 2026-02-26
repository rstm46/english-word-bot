CREATE TABLE IF NOT EXISTS users (
    id serial PRIMARY KEY,
    telegram_id bigint UNIQUE NOT NULL
);

CREATE TABLE IF NOT EXISTS words (
    id serial PRIMARY KEY,
    en_word text NOT NULL,
    ru_translate text NOT NULL,
    is_common boolean NOT NULL DEFAULT FALSE
);

CREATE TABLE IF NOT EXISTS user_words (
    user_id integer REFERENCES users(id) ON DELETE CASCADE,
    word_id integer REFERENCES words(id) ON DELETE CASCADE
);

ALTER TABLE words ADD CONSTRAINT unique_en_ru UNIQUE (en_word, ru_translate);
ALTER TABLE user_words ADD CONSTRAINT unique_user_word UNIQUE (user_id, word_id);

INSERT INTO words (en_word, ru_translate, is_common) VALUES 
    ('car', 'машина', TRUE),
    ('water', 'вода', TRUE),
    ('red', 'красный', TRUE),
    ('green', 'зелёный', TRUE),
    ('book', 'книга', TRUE),
    ('winter', 'зима', TRUE),
    ('apple', 'яблоко', TRUE),
    ('frog', 'лягушка', TRUE),
    ('window', 'окно', TRUE),
    ('yellow', 'жёлтый', TRUE)
ON CONFLICT (en_word, ru_translate) DO NOTHING;