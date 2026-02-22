import psycopg2
import os
from dotenv import load_dotenv


load_dotenv()

DB_CONFIG = {
    'host': os.getenv('DB_HOST', 'localhost'),
    'database': os.getenv('DB_NAME', 'english_bot'),
    'user': os.getenv('DB_USER', 'postgres'),
    'password': os.getenv('DB_PASSWORD')
}

def get_connection():
    """Создаёт подключение к базе данных PostgreSQL"""
    return psycopg2.connect(**DB_CONFIG)

def ensure_user_exists(telegram_id):
    """Регистрирует пользователя и привязывает к нему все общие слова. Вызывается при первом /start."""
    
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                INSERT INTO users (telegram_id)
                VALUES (%s)
                ON CONFLICT (telegram_id) DO NOTHING;
            """, (telegram_id,))
            
            cur.execute("""
                INSERT INTO user_words (user_id, word_id)
                SELECT u.id, w.id
                FROM users u
                CROSS JOIN words w
                WHERE u.telegram_id = %s AND w.is_common = TRUE
                ON CONFLICT DO NOTHING;
            """, (telegram_id,))


def add_user_word(telegram_id, en_word, ru_translate):
    print(f"🔵 add_user_word вызван: telegram_id={telegram_id}, en_word={en_word}, ru_translate={ru_translate}")
    
    try:
        with get_connection() as conn:
            print("🟢 Соединение с БД установлено")
            
            with conn.cursor() as cur:
                # 1. Убедимся, что пользователь существует
                cur.execute("""
                    INSERT INTO users (telegram_id)
                    VALUES (%s)
                    ON CONFLICT (telegram_id) DO NOTHING;
                """, (telegram_id,))
                print("🟢 Пользователь проверен/создан")
                
                # 2. Добавляем слово
                cur.execute("""
                    INSERT INTO words (en_word, ru_translate, is_common)
                    VALUES (%s, %s, FALSE)
                    RETURNING id;
                """, (en_word, ru_translate))
                result = cur.fetchone()
                print(f"🟢 Результат INSERT в words: {result}")
                
                if not result:
                    raise Exception("Не удалось добавить слово в БД")
                word_id = result[0]
                
                # 3. Привязываем к пользователю
                cur.execute("""
                    INSERT INTO user_words (user_id, word_id)
                    SELECT u.id, %s
                    FROM users u
                    WHERE u.telegram_id = %s;
                """, (word_id, telegram_id))
                print(f"🟢 Слово {word_id} привязано к пользователю {telegram_id}")
                
                conn.commit()
                print("✅ Транзакция закоммичена")
                
                # Проверим, что слово действительно добавилось
                cur.execute("""
                    SELECT w.en_word, w.ru_translate
                    FROM words w
                    JOIN user_words uw ON w.id = uw.word_id
                    JOIN users u ON uw.user_id = u.id
                    WHERE u.telegram_id = %s AND w.en_word = %s;
                """, (telegram_id, en_word))
                
                check = cur.fetchone()
                if check:
                    print(f"✅ Слово {check[0]} → {check[1]} успешно найдено в БД после добавления")
                else:
                    print(f"❌ Слово НЕ найдено в БД после добавления!")
                    
    except Exception as e:
        print(f"🔴 ОШИБКА в add_user_word: {type(e).__name__}: {e}")
        import traceback
        traceback.print_exc()
        raise


def get_random_word_and_fake_options(telegram_id):
    """Возвращает кортеж: (правильное_англ_слово, русский_перевод, [3_неправильных_перевода])"""
    
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT w.en_word, w.ru_translate
                FROM words w
                JOIN user_words uw ON w.id = uw.word_id
                JOIN users u ON uw.user_id = u.id
                WHERE u.telegram_id = %s
                ORDER BY RANDOM()
                LIMIT 1;
                """, (telegram_id,))
            result = cur.fetchone()
            if not result:
                return None
            correct_en, correct_ru = result
            
            # Получаем 3 неправильных перевода
            cur.execute("""
                SELECT en_word
                FROM words
                WHERE en_word != %s
                ORDER BY RANDOM()
                LIMIT 3;
                """, (correct_en,))
            fake_options = [row[0] for row in cur.fetchall()]
            
            # Если не хватает — добавим заглушки
            while len(fake_options) < 3:
                fake_options.append('???')
            return correct_en, correct_ru, fake_options
        
        
def delete_user_word(telegram_id, en_word):
    """Удаляет слово ИЗ ЛИЧНОГО СПИСКА пользователя (не из общей таблицы!)"""
    
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                DELETE FROM user_words
                USING words w, users u
                WHERE user_words.word_id = w.id
                  AND user_words.user_id = u.id
                  AND u.telegram_id = %s
                  AND w.en_word = %s;
            """, (telegram_id, en_word))
            