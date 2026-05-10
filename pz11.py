import mysql.connector
import time

DB_CONFIG = {
    'host': 'localhost',
    'user': 'admin',
    'password': 'admin',
    'database': 'pz11',
    'port': 3306
}

QUERIES = [
    ("Q1", "SELECT artists, COUNT(*) as cnt FROM dataset_spotify GROUP BY artists ORDER BY cnt DESC LIMIT 10"),
    ("Q2", "SELECT track_name, artists, popularity FROM dataset_spotify WHERE track_genre = 'pop' AND popularity > 70 ORDER BY popularity DESC"),
    ("Q3", "SELECT track_name, energy, danceability FROM dataset_spotify WHERE energy > 0.8 AND danceability > 0.7 ORDER BY energy DESC LIMIT 50"),
    ("Q4", "SELECT track_genre, AVG(duration_ms)/1000 as avg_sec FROM dataset_spotify GROUP BY track_genre"),
    ("Q5", "SELECT track_name, artists FROM dataset_spotify WHERE track_name LIKE '%love%' LIMIT 50"),
    ("Q6", "SELECT track_name, tempo FROM dataset_spotify WHERE explicit = TRUE AND tempo > 140 ORDER BY tempo DESC"),
    ("Q7", "SELECT CASE WHEN valence < 0.3 THEN 'sad' WHEN valence < 0.7 THEN 'neutral' ELSE 'happy' END as mood, COUNT(*) FROM dataset_spotify GROUP BY mood"),
    ("Q8", "SELECT artists, MAX(tempo)-MIN(tempo) as range_tempo FROM dataset_spotify GROUP BY artists HAVING COUNT(*) >= 5 ORDER BY range_tempo DESC LIMIT 10"),
    ("Q9", "SELECT AVG(CASE WHEN popularity >= 80 THEN energy END) as high_pop_energy, AVG(CASE WHEN popularity < 40 THEN energy END) as low_pop_energy FROM dataset_spotify"),
    ("Q10", "SELECT t1.track_name, t1.popularity FROM dataset_spotify t1 WHERE t1.popularity > (SELECT AVG(popularity) FROM dataset_spotify t2 WHERE t2.track_genre = t1.track_genre) AND t1.energy > 0.6 LIMIT 20")
]


def run_queries(conn):
    """Выполняет запросы и возвращает список с замерами времени"""
    results = []
    cursor = conn.cursor()
    for name, sql in QUERIES:
        start = time.perf_counter()
        cursor.execute(sql)
        cursor.fetchall()
        end = time.perf_counter()
        ms = round((end - start) * 1000, 2)
        results.append({'query': name, 'time_ms': ms})
        print(f"  {name}: {ms} мс")
    cursor.close()
    return results

def manage_indexes(conn, action='drop'):
    """Удаляет или создаёт индексы на часто используемых столбцах"""
    cursor = conn.cursor()
    if action == 'drop':
        cursor.execute("SHOW INDEX FROM dataset_spotify WHERE Key_name != 'PRIMARY'")
        for row in cursor.fetchall():
            try: cursor.execute(f"ALTER TABLE dataset_spotify DROP INDEX {row[2]}")
            except: pass
    else:
        idx_sql = [
            "CREATE INDEX idx_track_genre ON dataset_spotify (track_genre)",
            "CREATE INDEX idx_popularity ON dataset_spotify (popularity)",
            "CREATE INDEX idx_artists ON dataset_spotify (artists)",
            "CREATE INDEX idx_energy ON dataset_spotify (energy)",
            "CREATE INDEX idx_danceability ON dataset_spotify (danceability)",
            "CREATE INDEX idx_tempo ON dataset_spotify (tempo)",
            "CREATE INDEX idx_explicit ON dataset_spotify (explicit)",
            "CREATE INDEX idx_valence ON dataset_spotify (valence)",
            "CREATE INDEX idx_track_name ON dataset_spotify (track_name(50))"
        ]
        for sql in idx_sql:
            try:
                cursor.execute(sql)
            except:
                pass
    conn.commit()
    cursor.close()

def main():
    conn = mysql.connector.connect(**DB_CONFIG)
    print("🔌 Подключено к БД\n")

    print("⏱️  Тест БЕЗ индексов:")
    manage_indexes(conn, 'drop')
    res_no = run_queries(conn)

    print("\n🔨 Создание индексов...")
    manage_indexes(conn, 'create')

    print("\n⏱️  Тест С индексами:")
    res_with = run_queries(conn)

    conn.close()

if __name__ == "__main__":
    main()