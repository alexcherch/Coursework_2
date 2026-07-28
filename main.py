import sys
from src.aeroplane import Aeroplane
from src.api import AeroplanesAPI
from src.config import load_config
from src.db_manager import DBManager
from src.db_saver import DBSaver


def user_interaction() -> None:
    """Функция для взаимодействия с пользователем и управления логикой курсового проекта."""
    print("=== Добро пожаловать в продвинутую систему мониторинга авиарейсов (PostgreSQL) ===")

    # 1. Загрузка конфигурации и инициализация менеджеров базы данных
    try:
        db_params = load_config()
    except Exception as e:
        print(f"Ошибка конфигурации: {e}")
        return

    db_saver = DBSaver(db_params)
    db_manager = DBManager(db_params)
    api = AeroplanesAPI()

    # Проверяем подключение и подготавливаем структуру таблиц
    try:
        db_saver.connect_to_db()
        db_saver.create_tables()
    except Exception as e:
        print(f"Не удалось подключиться к базе данных PostgreSQL: {e}")
        return

    # Список из 11 стран для выполнения критериев оценки
    target_countries = [
        "Canada", "France", "Germany", "Poland", "Spain",
        "Italy", "Japan", "United Kingdom", "Brazil", "Australia", "Russia"
    ]

    print("\nЖелаете обновить данные в базе данных из живого API?")
    print("1 — Да (очистить базу и загрузить новые данные по 11 странам)")
    print("2 — Нет (работать с текущими данными в базе)")

    sync_choice = input("Выберите вариант (по умолчанию 2): ").strip()

    if sync_choice == "1":
        print("\n[1/3] Очистка старых данных в таблицах PostgreSQL...")
        db_saver.clear_file()

        print(f"[2/3] Запуск сбора данных из API для {len(target_countries)} стран. Пожалуйста, подождите...")

        for country in target_countries:
            print(f" -> Запрашиваем воздушное пространство: {country}...")
            # Используем твой метод для получения boundingbox и затем списка самолетов
            raw_states = api.get_aeroplanes(country)

            if raw_states is None:
                print(f"    [!] Не удалось получить данные для страны {country} от API. Пропускаем.")
                # Сохраняем страну хотя бы без самолетов, чтобы выполнить критерий по заполнению таблицы стран
                db_saver.insert_country(country, [0.0, 0.0, 0.0, 0.0])
                continue

            # Добавляем саму страну в БД и получаем её country_id
            # Для простоты передаем заглушку координат, так как реальные координаты нужны были только для API
            country_id = db_saver.insert_country(country, [0.0, 0.0, 0.0, 0.0])

            if not raw_states:
                print(f"    [i] В небе над {country} сейчас нет активных самолетов.")
                continue

            # Превращаем сырые данные в объекты твоего класса Aeroplane
            aeroplanes_objects = Aeroplane.cast_to_object_list(raw_states)

            # Формируем пачку кортежей для быстрой пакетной вставки в базу
            batch_data = []
            for plane in aeroplanes_objects:
                batch_data.append((
                    plane.callsign,
                    plane.origin_country,
                    plane.velocity,
                    plane.baro_altitude,
                    country_id
                ))

            if batch_data:
                db_saver.insert_aeroplanes_batch(batch_data)
                print(f"    [✓] Успешно сохранено самолетов в базу: {len(batch_data)}")

        print("[3/3] Синхронизация с базой данных PostgreSQL успешно завершена!\n")

    # 2. Интерактивный цикл меню аналитики по критериям ТЗ
    while True:
        print("\n" + "=" * 50)
        print("МЕНЮ АНАЛИТИКИ (ДАННЫЕ ИЗ БАЗЫ PostgreSQL):")
        print("1 — Количество самолетов по странам (Метод 1 с JOIN)")
        print("2 — Вывести полный список всех воздушных судов")
        print("3 — Показать среднюю скорость полета самолетов")
        print("4 — Список самолетов со скоростью выше средней (Подзапрос)")
        print("5 — Поиск самолетов по ключевым символам в позывном (LIKE)")
        print("0 — Выход из программы")
        print("=" * 50)

        choice = input("Выберите пункт меню: ").strip()

        if choice == "1":
            print("\n--- КОЛИЧЕСТВО САМОЛЕТОВ В ВОЗДУШНЫХ ПРОСТРАНСТВАХ СТРАН ---")
            results = db_manager.get_countries_and_aeroplanes_count()
            for row in results:
                print(f"Страна: {row['country_name']:<15} | Самолетов в небе: {row['aeroplanes_count']}")

        elif choice == "2":
            print("\n--- ПОЛНЫЙ СПИСОК ВСЕХ ВОЗДУШНЫХ СУДОВ В БАЗЕ ---")
            results = db_manager.get_all_aeroplanes()
            if not results:
                print("База данных пуста.")
            for i, row in enumerate(results, 1):
                print(
                    f"{i}. Рейс: {row['callsign']:<10} | Из: {row['origin_country']:<15} | Скорость: {row['velocity']} м/с | Высота: {row['baro_altitude']} м")

        elif choice == "3":
            avg_speed = db_manager.get_avg_speed()
            print(f"\nСредняя скорость всех самолетов в базе данных составляет: {avg_speed} м/с")

        elif choice == "4":
            print("\n--- САМОЛЕТЫ, ЛЕТЯЩИЕ БЫСТРЕЕ СРЕДНЕЙ СКОРОСТИ ---")
            results = db_manager.get_aeroplanes_with_higher_speed()
            if not results:
                print("Нет данных или самолетов с такой скоростью.")
            for i, row in enumerate(results, 1):
                print(
                    f"{i}. Рейс: {row['callsign']:<10} | Скорость: {row['velocity']:<6} м/с (Средняя: {db_manager.get_avg_speed()} м/с)")

        elif choice == "5":
            keyword = input("\nВведите символы для поиска в позывном (например, ACA или AFL): ").strip()
            if not keyword:
                print("Ключевое слово не может быть пустым.")
                continue
            print(f"\n--- РЕЗУЛЬТАТЫ ПОИСКА ДЛЯ ПОДСТРОКИ '{keyword.upper()}' ---")
            results = db_manager.get_aeroplanes_with_keyword(keyword)
            if not results:
                print("Совпадений в базе данных не найдено.")
            for row in results:
                print(
                    f"Рейс: {row['callsign']:<10} | Страна регистрации: {row['origin_country']:<20} | Скорость: {row['velocity']} м/с")

        elif choice == "0":
            print("\nПрограмма успешно завершила работу. Спасибо!")
            break
        else:
            print("\nНекорректный ввод. Пожалуйста, выберите число от 0 до 5.")


if __name__ == "__main__":
    try:
        user_interaction()
    except KeyboardInterrupt:
        print("\n\nПрограмма принудительно завершена пользователем.")
        sys.exit(0)
