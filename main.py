import sys
from src.api import AeroplanesAPI
from src.aeroplane import Aeroplane
from src.saver import JSONSaver


def user_interaction() -> None:
    """Функция для взаимодействия с пользователем через консоль."""
    print("=== Добро пожаловать в систему мониторинга авиарейсов ===")

    # Инициализируем коннекторы
    api = AeroplanesAPI()
    json_saver = JSONSaver()

    # 1. Запрос страны для поиска самолётов в её воздушном пространстве
    country_query = input("Введите название страны для поиска самолетов (на английском, например, Canada): ").strip()
    if not country_query:
        print("Название страны не может быть пустым. Выход из программы.")
        return

    print(f"\nЗапрашиваем данные из OpenSky Network для воздушного пространства: {country_query}...")
    raw_states = api.get_aeroplanes(country_query)

    if raw_states is None:
        print("Не удалось получить данные от API. Проверьте интернет-соединение или название страны.")
        return

    if not raw_states:
        print(f"В данный момент в воздушном пространстве страны {country_query} нет активных самолетов.")
        return

    # 2. Преобразуем сырой JSON-ответ в список красивых объектов Aeroplane
    aeroplanes = Aeroplane.cast_to_object_list(raw_states)
    print(f"Успешно обнаружено самолетов: {len(aeroplanes)}")

    # Сохраняем все найденные самолёты в наш JSON-файл
    for plane in aeroplanes:
        json_saver.add_aeroplane(plane)
    print("Данные успешно синхронизированы с локальным файлом aeroplanes.json.")

    # 3. Получение ТОП-N самолётов по высоте полета (сортировка DESC)
    while True:
        try:
            top_n_input = input("\nВведите количество самолетов для вывода в ТОП по высоте (N): ").strip()
            top_n = int(top_n_input)
            if top_n <= 0:
                print("Количество должно быть больше нуля. Попробуйте еще раз.")
                continue
            break
        except ValueError:
            print("Ошибка: Введите корректное целое число.")

    # Сортируем по убыванию высоты (DESC) через встроенную сортировку Python,
    # которая под капотом использует наш магический метод __lt__
    sorted_by_altitude = sorted(aeroplanes, reverse=True)
    top_aeroplanes = sorted_by_altitude[:top_n]

    print(f"\n--- ТОП-{len(top_aeroplanes)} САМОЛЕТОВ ПО ВЫСОТЕ ПОЛЕТА (УБЫВАНИЕ) ---")
    for index, plane in enumerate(top_aeroplanes, start=1):
        print(f"{index}. {plane}")

    # 4. Фильтрация по стране регистрации (из уже полученных данных)
    filter_country = input(
        "\nВведите страну регистрации для фильтрации полученных самолетов (например, United States): ").strip()
    if filter_country:
        # Используем критерии для поиска в файле, как просило ТЗ (Шаг 3)
        search_criteria = {"origin_country": filter_country}
        filtered_dicts = json_saver.get_aeroplanes_by_criteria(search_criteria)

        print(f"\n--- САМОЛЕТЫ С РЕГИСТРАЦИЕЙ В {filter_country.upper()} (ИЗ БАЗЫ ХРАНИЛИЩА) ---")
        if not filtered_dicts:
            print("Совпадений в базе данных не найдено.")
        else:
            for item in filtered_dicts:
                print(
                    f"Рейс: {item['callsign']} | "
                    f"Скорость: {item['velocity']} м/с | "
                    f"Высота: {item['baro_altitude']} м"
                )

    print("\nПрограмма успешно завершила работу. Спасибо!")


if __name__ == "__main__":
    try:
        user_interaction()
    except KeyboardInterrupt:
        print("\nПрограмма принудительно завершена пользователем.")
        sys.exit(0)
