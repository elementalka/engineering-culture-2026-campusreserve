# Пайплайн CampusReserve

## Дефект 1. Lint стартував без вихідних файлів

У job `lint` крок Python із pip cache виконувався в порожній робочій
директорії. Action шукав `pyproject.toml` або `requirements.txt` і завершувався
ще до `make lint`. Це видно у [журналі lint](https://github.com/elementalka/engineering-culture-2026-campusreserve/actions/runs/48536259556/job/149116286407).

Попереду налаштування Python додано `actions/checkout@v7`. Тепер `make lint`
читає правила з `pyproject.toml` і перевіряє форматування та лінтер.

## Дефект 2. CI не запускався для PR

Початковий `ci.yml` реагував лише на push у `main`. Для коміту імпорту
`c9f42da` відкриття [PR #18](https://github.com/elementalka/engineering-culture-2026-campusreserve/pull/18)
запустило [перевірку курсу](https://github.com/elementalka/engineering-culture-2026-campusreserve/actions/runs/48536199783),
але не workflow CI. У PR не було контекстів `lint` і `test`, потрібних для ruleset.

Додано подію `pull_request` поруч із push у `main`. Перший CI на PR із трьома
job зафіксовано [тут](https://github.com/elementalka/engineering-culture-2026-campusreserve/actions/runs/48536259556).

## Дефект 3. Job test приховував падіння pytest

Для перевірки сигналу тест на відсутній запис тимчасово очікував HTTP 200
замість 404. У [першому прогоні](https://github.com/elementalka/engineering-culture-2026-campusreserve/actions/runs/48536461679)
pytest зафіксував падіння. Job `test` залишився зеленим через `continue-on-error`,
а `build` упав на тому самому тесті.

Після видалення `continue-on-error` [повторний прогін](https://github.com/elementalka/engineering-culture-2026-campusreserve/actions/runs/48536592964)
з тим самим тестом позначив `test` як failure, а `lint` пройшов. Правильне
очікування 404 відновлено окремим revert. Цей тест також перевіряє тіло відповіді.

## Як відтворити перевірки

- `make lint` перевіряє форматування й правила Ruff.
- `make test` запускає повний pytest.
- Job `build` додає `pytest-cov`, запускає `make test` із
  `PYTEST_ADDOPTS="--cov=app --cov=legacy --cov-report=html"` і зберігає
  `htmlcov/` як артефакт `coverage-html`.
- `lint` і `test` є воротами злиття. Гілка має бути актуальною відносно
  `main`. `build` дає діагностику покриття.
- Workflow [«Мутанти курсу»](https://github.com/elementalka/engineering-culture-2026-campusreserve/actions/workflows/mutants.yml)
  перевіряє публічну функцію ціни на чотирьох підмінах. Початковий результат
  [0/4](https://github.com/elementalka/engineering-culture-2026-campusreserve/actions/runs/48536188578),
  після додавання тестів [4/4](https://github.com/elementalka/engineering-culture-2026-campusreserve/actions/runs/48536330968).
