import xml.etree.ElementTree as ET
import csv
import matplotlib.pyplot as plt


# функція виведення
def print_products(products=None):
    if products is None:
        # Якщо параметр не передано  завантажуємо дані з файлу
        products = load(copy)
        if not products:
            print("Не вдалося завантажити товари")
            return

    # виведення товарів
    print(f"\nЗнайдено {len(products)} товарів:")
    for product in products:
        print(f"  ID: {product['id']}, {product['name']} - {product['price']} грн категорія: {product['category']}, кількість: {product['stock']}, виробник: {product['manufacturer']}")

    # виведення статистики
    statistics(products)


# функція для завантаження даних
def load(filename):
    try:
        tree = ET.parse(filename)
        root = tree.getroot()
        products = []
        # рекурсивний обхід елементів дерева
        for product in root.iter('product'):
            try:
                product_data = {
                    'id': product.get('id'),
                    'name': product.findtext('name'),
                    'category': product.findtext('category'),
                    'price': float(product.findtext('price')),
                    'stock': int(product.findtext('stock')),
                    'manufacturer': product.findtext('manufacturer')
                }

                # Перевірка чи всі поля заповнені
                all_filled = True
                for value in product_data.values():
                    if not value:
                        all_filled = False
                        break

                if all_filled:
                    products.append(product_data)
            except:
                continue

        return products
    except:
        print("Помилка читання файлу")
        return []


# функція виведення статистики
def statistics(products):
    if not products:
        print("Немає товарів для відображення статистики")
        return

    total_products = len(products)

    # Середня ціна
    total_price = 0
    for product in products:
        total_price += product['price']
    average_price = total_price / total_products

    # Загальна вартість запасів
    total_value = 0
    for product in products:
        total_value += product['price'] * product['stock']

    # Унікальні виробники
    manufacturers = set()
    for product in products:
        manufacturers.add(product['manufacturer'])

    # Розподіл по категоріях
    categories_count = {}
    for product in products:
        cat = product['category']
        if cat in categories_count:
            categories_count[cat] += 1
        else:
            categories_count[cat] = 1

    # Вивід статистики
    print(f"Кількість товарів: {total_products}")
    print(f"Середня ціна: {average_price:.2f} грн")
    print(f"Загальна вартість запасів: {total_value} грн")
    print(f"Унікальних виробників: {len(manufacturers)}")
    print("\nРозподіл по категоріях:")
    for category_name, count in categories_count.items():
        print(f"  {category_name}: {count} товарів")


# функція для збереження результатів у файл csv
def save(products):
    try:
        with open("results.csv", 'w', newline='', encoding='windows-1251') as file:
            writer = csv.DictWriter(file, fieldnames=['id', 'name', 'category', 'price', 'stock', 'manufacturer'])
            writer.writeheader()
            writer.writerows(products)
        print("Результати збережено у results.csv")
        return True
    except Exception as e:
        print("Помилка збереження у файл")
        print(e)
        return False


# функція для додавання нового товару
def add(filename):
    try:
        tree = ET.parse(filename)
        root = tree.getroot()
    except:
        print("Помилка читання файлу")
        return

    try:
        product_id = input("ID товару: ")
        name = input("Назва товару: ")
        category = input("Категорія: ")
        price = float(input("Ціна: "))
        stock = int(input("Кількість: "))
        manufacturer = input("Виробник: ")
    except:
        print("Помилка: некоректний формат даних (ціна та залишок мають бути числами)")
        return

    # Перевірка чи вже є товар з таким ID
    for product in root.iter('product'):
        if product.get('id') == product_id:
            print(f"Помилка: товар з ID {product_id} вже існує")
            return

    # Створення нового товару
    new_product = ET.Element('product')
    new_product.set('id', product_id)

    ET.SubElement(new_product, 'name').text = name
    ET.SubElement(new_product, 'category').text = category
    ET.SubElement(new_product, 'price').text = str(price)
    ET.SubElement(new_product, 'stock').text = str(stock)
    ET.SubElement(new_product, 'manufacturer').text = manufacturer

    root.append(new_product)

    tree.write(filename)
    print(f"Товар {name} успішно доданий")


# функція для зміни даних товару
def change(filename):
    try:
        tree = ET.parse(filename)
        root = tree.getroot()
    except:
        print("Помилка читання файлу")
        return

    product_id = input("\nВведіть ID товару для зміни: ")

    # Пошук товару
    product_to_change = None
    for product in root.findall('product'):
        if product.get('id') == product_id:
            product_to_change = product
            break

    if product_to_change is None:
        print("Товар з таким ID не знайдений")
        return

    # Виведення поточних даних товару
    print(f"\nПоточні дані товару:")
    print(f"  Назва: {product_to_change.findtext('name')}")
    print(f"  Категорія: {product_to_change.findtext('category')}")
    print(f"  Ціна: {product_to_change.findtext('price')} грн")
    print(f"  Кількість: {product_to_change.findtext('stock')}")
    print(f"  Виробник: {product_to_change.findtext('manufacturer')}")

    # Вибір поля для зміни
    print("\nЩо бажаєте змінити?")
    print("1 - Ціну")
    print("2 - Кількість")
    print("3 - ID")
    print("4 - Назву")
    print("5 - Категорію")
    print("6 - Виробника")

    try:
        field_choice = int(input("Оберіть поле для зміни: "))
    except ValueError:
        print("Некоректний вибір")
        return

    try:
        if field_choice == 1:
            new_price = float(input("Введіть нову ціну: "))
            product_to_change.find('price').text = str(new_price)
            print(f"Ціну товару змінено на {new_price} грн")

        elif field_choice == 2:
            new_stock = int(input("Введіть нову кількість: "))
            product_to_change.find('stock').text = str(new_stock)
            print(f"Кількість товару змінено на {new_stock}")

        elif field_choice == 3:
            new_id = input("Введіть новий ID: ")

            # Перевірка чи новий ID не зайнятий
            for product in root.findall('product'):
                if product.get('id') == new_id and product != product_to_change:
                    print(f"Помилка: товар з ID {new_id} вже існує")
                    return

            product_to_change.set('id', new_id)
            print(f"ID товару змінено на {new_id}")

        elif field_choice == 4:
            new_name = input("Введіть нову назву: ")
            product_to_change.find('name').text = new_name
            print(f"Назву товару змінено на '{new_name}'")

        elif field_choice == 5:
            new_category = input("Введіть нову категорію: ")
            product_to_change.find('category').text = new_category
            print(f"Категорію товару змінено на '{new_category}'")

        elif field_choice == 6:
            new_manufacturer = input("Введіть нового виробника: ")
            product_to_change.find('manufacturer').text = new_manufacturer
            print(f"Виробника товару змінено на '{new_manufacturer}'")

        else:
            print("Некоректний вибір")
            return

        # Збереження змін
        tree.write(filename)
        print("Зміни успішно збережено")

    except:
        print("Помилка: некоректний формат даних")



# функція для видалення товару
def delete(filename):
    try:
        tree = ET.parse(filename)
        root = tree.getroot()
    except:
        print("Помилка читання файлу")
        return

    product_id = input("\nВведіть ID товару для видалення: ")

    found = False
    for product in root.findall('product'):
        if product.get('id') == product_id:
            root.remove(product)
            found = True
            break

    if found:
        tree.write(filename)
        print(f"Товар з ID {product_id} успішно видалений")
    else:
        print("Товар з таким ID не знайдений")


# функція сортування
def Sort():
    products = load(copy)
    if not products:
        print("Не вдалося завантажити товари")
        return

    # перевірка наявності товару
    if not products:
        print("Немає товарів для сортування")
        return

    # вибір критерію сортування
    print("\nСортування товарів:")
    print("1 - За назвою (A-Я)")
    print("2 - За назвою (Я-A)")
    print("3 - За ціною (зростання)")
    print("4 - За ціною (спадання)")
    print("5 - За кількістю (зростання)")
    print("6 - За кількістю (спадання)")
    print("7 - За ID (зростання)")
    print("8 - За ID (спадання)")

    try:
        choice = int(input("Оберіть критерій сортування: "))
    except ValueError:
        print("Некоректний вибір")
        return

    # створення копії з якою безпосередньо і буде відбуватися сортування
    sorted_products = products.copy()

    if choice == 1:
        sorted_products.sort(key=lambda x: x['name'])
    elif choice == 2:
        sorted_products.sort(key=lambda x: x['name'], reverse=True)
    elif choice == 3:
        sorted_products.sort(key=lambda x: x['price'])
    elif choice == 4:
        sorted_products.sort(key=lambda x: x['price'], reverse=True)
    elif choice == 5:
        sorted_products.sort(key=lambda x: x['stock'])
    elif choice == 6:
        sorted_products.sort(key=lambda x: x['stock'], reverse=True)
    elif choice == 7:
        sorted_products.sort(key=lambda x: x['id'])
    elif choice == 8:
        sorted_products.sort(key=lambda x: x['id'], reverse=True)
    else:
        print("Некоректний вибір")
        return

    # виведення результату
    print(f"\nВідсортовані товари:")
    print_products(sorted_products)

    # збереження у файл
    save_choice = input("\nЗберегти результати у CSV? (y/n): ").lower()
    if save_choice == 'y':
        save(sorted_products)


# функція для фільтрації
def filter():
    products = load(copy)
    if not products:
        print("Не вдалося завантажити товари")
        return


    # Збираємо категорії
    categories = set()
    for product in products:
        categories.add(product['category'])


    # Знаходимо мінімальну та максимальну ціну
    min_price = products[0]['price']
    max_price = products[0]['price']
    for product in products:
        if product['price'] < min_price:
            min_price = product['price']
        if product['price'] > max_price:
            max_price = product['price']

    print(f"\nДоступні категорії: {', '.join(categories)}")
    print(f"Діапазон цін: від {min_price} до {max_price} грн")

    category_filter = input("\nВведіть категорію для фільтрації (або Enter для пропуску): ").strip()
    min_price_filter = input("Введіть мінімальну ціну (або Enter для пропуску): ").strip()

    filtered_products = products.copy()  # Починаємо з усіх товарів

    # Фільтрація по категорії
    if category_filter:
        category_exist = False
        for cat in categories:
            if cat.lower() == category_filter.lower():
                category_exist = True
                break

        if not category_exist:
            category_filter = False
            print(f"Увага: категорія '{category_filter}' не знайдена! Доступні: {', '.join(categories)}")
        else:
            temp_products = []
            for product in filtered_products:
                if product['category'].lower() == category_filter.lower():
                    temp_products.append(product)
            filtered_products = temp_products
            print(f"Знайдено {len(filtered_products)} товарів у категорії '{category_filter}'")

    # Фільтрація по ціні
    if min_price_filter:
        try:
            min_price_val = float(min_price_filter)
            if min_price_val > max_price:
                print(f"Увага: мінімальна ціна {min_price_val} більша за максимальну ціну {max_price} у каталозі!")

            temp_products = []
            for product in filtered_products:
                if product['price'] >= min_price_val:
                    temp_products.append(product)
            filtered_products = temp_products
            print(f"Знайдено {len(filtered_products)} товарів з ціною від {min_price_val}")
        except ValueError:
            print("Невірний формат ціни")

    #перевірка чи є результати після фільтрації
    if not filtered_products:
        print("Не знайдено товарів за вказаними критеріями")
        return

    # виведення результату
    print(f"\nРезультати фільтрації:")
    print_products(filtered_products)

    # побудова діаграми
    chart(filtered_products, category_filter)

    # збереження у файл
    save_choice = input("\nЗберегти результати у CSV? (y/n): ").lower()
    if save_choice == 'y':
        save(filtered_products)


# фнкція для побудови діаграми
def chart(filtered_products, category_filter):
    if not filtered_products:
        return

    plt.figure(figsize=(12, 6))

    if category_filter:
        # Якщо обрана одна категорія будується діаграма за товарами
        product_names = []
        prices = []

        for product in filtered_products:
            product_names.append(f"{product['id']}: {product['name']}")
            prices.append(product['price'])

        # Створення діаграми
        plt.bar(product_names, prices, color='lightgreen', edgecolor='darkgreen')
        plt.title(f'Ціни товарів у категорії "{category_filter}"', fontsize=14)
        plt.xlabel('Товари (ID: Назва)')
        plt.ylabel('Ціна (грн)')
        plt.xticks(rotation=45, ha='right')

        # Додавання цін на стовпці
        i = 0
        while i < len(prices):
            plt.text(i, prices[i], f'{prices[i]:.2f}', ha='center', va='bottom', fontsize=9)
            i += 1

    else:
        # Якщо всі категорії будується діаграма за категоріями
        categories = {}

        # Збираємо ціни по категоріям
        for product in filtered_products:
            category_name = product['category']
            if category_name not in categories:
                categories[category_name] = []
            categories[category_name].append(product['price'])

        avg_prices = {}
        for category in categories:
            prices = categories[category]
            total_price = sum(prices)
            avg_prices[category] = total_price / len(prices)

        # Готуємо дані для діаграми
        category_names = []
        average_prices = []
        for i in avg_prices:
            category_names.append(i)
            average_prices.append(avg_prices[i])

        # Створення діаграми
        plt.bar(category_names, average_prices, color='lightcoral', edgecolor='darkred')
        plt.title('Середні ціни по категоріям', fontsize=14)
        plt.xlabel('Категорії')
        plt.ylabel('Середня ціна (грн)')

        # Додавання середніх цін на стовпці
        i = 0
        while i < len(average_prices):
            plt.text(i, average_prices[i], f'{average_prices[i]:.2f}', ha='center', va='bottom')
            i += 1

    plt.tight_layout()
    plt.show()


original = "catalog.xml"
copy = "catalog_copy.xml"

try:
    # Створюємо копію з оригінального файлу
    with open(original, 'r', encoding='utf-8') as original_file:
        content = original_file.read()

    with open(copy, 'w', encoding='utf-8') as copy_file:
        copy_file.write(content)

    print(f"Створено робочу копію: {copy}")


except:
    print(f"Помилка при роботі з файлом")

while True:
    print("\n1 - Виведення товарів")
    print("2 - Фільтрація товарів")
    print("3 - Додати товар")
    print("4 - Видалити товар")
    print("5 - Змінити дані товару")
    print("6 - Сортувати товари")
    print("0 - Вийти")

    try:
        choice = int(input("Оберіть дію: "))
    except:
        print("Некоректний ввід")
        continue

    if choice == 1:
        print_products()
    elif choice == 2:
        filter()
    elif choice == 3:
        add(copy)
    elif choice == 4:
        delete(copy)
    elif choice == 5:
        change(copy)
    elif choice == 6:
        Sort()
    elif choice == 0:
        print("До побачення")
        break
    else:
        print("Невідома команда")