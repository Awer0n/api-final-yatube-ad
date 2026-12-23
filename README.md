# Yatube API

Сервер для чтения и публикации дневниковых записей. Клиент может показать
ленту, открыть сообщество, вывести обсуждение поста и найти автора среди
своих подписок. Публикации и комментарии редактирует только их автор.
Список подписок виден только владельцу.

## Локальный запуск

Для учебной версии используйте Python 3.10 и SQLite. В корне распакованного
репозитория создайте окружение и активируйте его.

Windows PowerShell:

```powershell
py -3.10 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Linux и macOS:

```bash
python3.10 -m venv .venv
source .venv/bin/activate
```

Далее выполните в этом же терминале:

```bash
python -m pip install -r requirements.txt
cd yatube_api
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Откройте [Redoc](http://127.0.0.1:8000/redoc/) или
[админку](http://127.0.0.1:8000/admin/). В админке можно создать группы
и второго пользователя для проверки подписок. Регистрация через API
отключена. Если переменная окружения DJANGO_SECRET_KEY не задана,
при каждом запуске создаётся новый ключ и старые токены перестают работать.
Проект настроен для локального обучения с DEBUG=True.

## Примеры запросов

Адрес сервера — http://127.0.0.1:8000. В примерах замените значения в угловых
скобках своими данными. Для чтения постов, групп и комментариев токен не нужен.

```http
GET /api/v1/posts/?limit=10&offset=0
```

Без limit сервер возвращает список. С limit ответ содержит count, next,
previous и results. Публикации идут от новых к старым.

### Вход

```http
POST /api/v1/jwt/create/
Content-Type: application/json

{"username": "<логин>", "password": "<пароль>"}
```

Используйте access для доступа к API. Для обновления отправьте
`{"refresh": "<refresh>"}` на POST /api/v1/jwt/refresh/.
Для проверки отправьте `{"token": "<access>"}` на POST /api/v1/jwt/verify/.

### Пост и комментарий

```http
POST /api/v1/posts/
Authorization: Bearer <access>
Content-Type: application/json

{"text": "Первая запись"}
```

Поле group принимает ID сообщества из GET /api/v1/groups/.
Для загрузки изображения используйте multipart/form-data и поле image.
Вместо 1 подставьте ID созданного поста.

```http
POST /api/v1/posts/1/comments/
Authorization: Bearer <access>
Content-Type: application/json

{"text": "Продолжение будет завтра"}
```

Для отдельной записи или комментария используйте GET, PUT, PATCH и DELETE
по адресам /api/v1/posts/1/ и /api/v1/posts/1/comments/1/.
Попытка изменить чужую запись возвращает 403.

### Подписки

```http
POST /api/v1/follow/
Authorization: Bearer <access>
Content-Type: application/json

{"following": "leo"}
```

Если пользователь leo существует, ответ при успехе содержит имена
подписчика и автора. Повторная подписка и подписка на себя возвращают 400.

```http
GET /api/v1/follow/?search=leo
Authorization: Bearer <access>
```

Без авторизации запросы к подпискам возвращают 401.

## Проверка

Из корня репозитория запустите `python -m pytest`. Описание коллекции
запросов есть в [postman_collection](postman_collection/README.md).
Запускайте set_up_data.sh только на отдельной тестовой копии проекта,
так как скрипт очищает базу данных.
