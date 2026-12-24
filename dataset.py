"""Проверка данных по варианту 12. Учебная реализация с помощью ChatGPT."""
from io import StringIO
from pathlib import Path
import pandas as pd

BASE = Path(__file__).resolve().parent
df = pd.read_csv(BASE / 'dataset.csv')
fields = list(df.columns[1:])
numbers = ['order_quantity', 'sales', 'discount', 'discount_value']
categories = [name for name in fields if name not in numbers]
labels = dict(zip(fields, ['Статус', 'Клиент', 'Дата', 'Количество',
                           'Продажи', 'Ставка', 'Скидка', 'Категория', 'Подкатегория']))
translations = {
    'Order Finished': 'Завершён', 'Order Returned': 'Возврат',
    'Order Cancelled': 'Отменён', 'Furniture': 'Мебель',
    'Office Supplies': 'Канцтовары', 'Technology': 'Техника',
    'Storage & Organization': 'Хранение', 'Binders & Binder Accessories': 'Папки',
    'Paper': 'Бумага', 'Appliances': 'Приборы', 'Bookcases': 'Стеллажи',
    'Copiers & Fax': 'Копиры и факсы', 'Computer Peripherals': 'Периферия',
    'Chairs & Chairmats': 'Кресла', 'Telephones & Communication': 'Связь',
    'Labels': 'Этикетки', 'Office Furnishings': 'Обстановка',
    'Pens & Art Supplies': 'Письмо', 'Tables': 'Столы',
    'Office Machines': 'Оргтехника', 'Rubber Bands': 'Резинки',
    'Envelopes': 'Конверты', 'Scissors, Rulers & Trimmers': 'Ножницы и линейки'
}


def summary():
    out = StringIO()
    print(df.shape, file=out)
    df.info(buf=out, show_counts=True)
    print('\nПропуски', df.isna().sum().to_string(), sep='\n', file=out)
    print('\nКолонка>\tсреднее\tмедиана\tотклонение', file=out)
    for col in numbers:
        s = df[col]
        print(f'{col}>\t{s.mean():.2f};\t{s.median():.2f};\t{s.std():.2f}', file=out)
    for col in categories:
        counts = df[col].value_counts(dropna=False)
        print('\n' + col, counts.to_string(), sep='\n', file=out)
    return out.getvalue()


def main():
    text = summary()
    (BASE / 'report.txt').write_text(text, encoding='utf-8')
    print(text, end='')


if __name__ == '__main__':
    main()
