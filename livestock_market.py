import csv
from pathlib import Path

with (Path(__file__).parent / 'provincial_livestock.csv').open(encoding='utf-8') as f:
    records = list(csv.DictReader(f))

leaders = {}
for row in records:
    animal = row['animal']
    leaders.setdefault(animal, {})[row['province']] = float(row['thousand_heads'])


def animal_discount(province, animal):
    counts = leaders.get(animal, {})
    if province not in counts:
        return 0
    # Game discount: 5–15%, scaled by the published top-five counts.
    return 0.05 + 0.10 * counts[province] / max(counts.values())


def order_reward(province, product):
    animals = {'Сүү': ['Адуу', 'Үхэр'], 'Ааруул': ['Адуу', 'Үхэр'],
               'Өрөм': ['Адуу', 'Үхэр'], 'Тараг': ['Адуу', 'Үхэр'],
               'Ноос': ['Хонь', 'Тэмээ'], 'Ноолуур': ['Ямаа']}
    featured = any(province in leaders.get(a, {}) for a in animals.get(product, []))
    return 200000 if featured else 180000
