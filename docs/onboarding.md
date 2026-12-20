# Onboarding

## Звіт, який написав я

За відсутності доступної таблиці ротації перевірено запасний
[репозиторій курсу](https://github.com/LyahovchukSergiy/sensor-log)
на чистому клоні `0b13a4d`. Клон і перший огляд зайняли 1,3 с. Для повного
проходу цього середовища бракувало Node.js і Docker. Після зупинки огляд
дерева показав, що package-lock.json відсутній.

Пропозиції до README: додати lock-файл для npm ci, зазначити Docker серед
вимог, створювати config.json перед збіркою та зіставити порт хоста 8080
із портом контейнера 4000. Останні два пункти підтверджені Dockerfile.
[Опублікований звіт у sensor-log](https://github.com/LyahovchukSergiy/sensor-log/issues/32).

## Зауваження про мій README

[Запит на зовнішню перевірку CampusReserve](https://github.com/elementalka/engineering-culture-2026-campusreserve/issues/40)
надіслано викладачеві. Очікується звіт із трьома зауваженнями.
Під час попередньої самоперевірки уточнено APP_ENV, додано runbook
і навігацію документації.
