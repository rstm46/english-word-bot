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

INSERT INTO words (en_word, ru_translate) VALUES 
					('car', 'машина'),
					('water', 'вода'),
					('red', 'красный'),
					('green', 'зелёный'),
					('book', 'книга'),
					('winter', 'зима'),
					('apple', 'яблоко'),
					('frog', 'лягушка'),
					('window', 'окно'),
					('yellow', 'жёлтый');
					