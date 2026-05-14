# Focus ML Service

HTTP-микросервис на **FastAPI** для сценариев ML продукта Focus: почасовое предсказание продуктивности и лёгкий NLP по тексту дневной заметки. Контракт JSON — **camelCase**, совместим с `System.Text.Json` в ASP.NET Core.

## Структура каталогов

```
Focus-ML/
├── app/
│   ├── __init__.py
│   ├── main.py              # приложение, CORS, логи, глобальный 500
│   ├── config.py            # pydantic-settings, env
│   ├── context.py           # contextvars: request id
│   ├── api/
│   │   ├── security.py      # X-Api-Key / Bearer
│   │   ├── deps.py          # внедрение сервисов
│   │   └── v1/
│   │       ├── router.py
│   │       ├── health.py
│   │       ├── productivity.py
│   │       └── notes.py
│   ├── middleware/
│   │   └── request_id.py
│   ├── schemas/             # Pydantic v2, alias под JSON
│   ├── services/            # оркестрация домена
│   └── ml/                  # протоколы, признаки, sklearn-загрузчики
├── data/demo/               # синтетический CSV (генерация scripts/generate_demo_dataset.py)
├── scripts/                 # generate_demo_dataset.py, train_demo_models.py
├── models/                  # demo_*.joblib (обучение scripts/train_demo_models.py)
├── requirements.txt
├── Dockerfile
└── README.md
```

## Временные зоны и сетка слотов

- Все даты в API — **ISO-8601**. Значения **без смещения часового пояса (naive)** интерпретируются как **UTC**.
- Почасовая сетка: `slotStart` — начало часа в UTC (`minute=second=microsecond=0`).
- Интервал полуоткрытый **`[from, to)`** после выравнивания: берётся `floor_hour_utc(from)`, затем для каждого часа `slotStart` пока `slotStart < to_utc`. Если `to <= from` после нормализации или пустой интервал — возвращается `scores: []`.

## Как запустить приложение

### Требования

- **Python 3.11+** (рекомендуется 3.12; на 3.14 зависимости подбираются pip под доступные колёса).
- Терминал открыт **в корне репозитория** (`Focus-ML`), откуда видны каталоги `app/` и `models/`.

### Модели перед первым запуском

Сервис при старте запроса загружает файлы:

- `models/demo_productivity.joblib`
- `models/demo_nlp.joblib`

Если их нет (клон без артефактов), один раз выполни:

```bash
python scripts/generate_demo_dataset.py
python scripts/train_demo_models.py
```

### Локальный запуск (Windows, PowerShell)

```powershell
cd путь\к\Focus-ML
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload --host 127.0.0.1 --port 8080
```

Если команда `uvicorn` не находится:

```powershell
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8080
```

### Локальный запуск (Linux / macOS)

```bash
cd /path/to/Focus-ML
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --host 127.0.0.1 --port 8080
```

### На каком адресе работает сервис

При `--host 127.0.0.1 --port 8080` сервис доступен **только с твоей машины**:

| Назначение | URL |
|------------|-----|
| Базовый адрес API | `http://127.0.0.1:8080` |
| Проверка живости | `http://127.0.0.1:8080/health` |
| Готовность | `http://127.0.0.1:8080/ready` |
| Интерактивная документация (Swagger) | `http://127.0.0.1:8080/docs` |

Чтобы принимать запросы из локальной сети (другой ПК, телефон в Wi‑Fi), запусти с **`--host 0.0.0.0`** и обращайся по IP компьютера, например `http://192.168.1.10:8080` (порт тот же, если не менял).

После изменения файлов `models/demo_*.joblib` **перезапусти процесс** `uvicorn`, чтобы подтянуть новую модель (в памяти кэшируются зависимости).

### Переменные окружения (опционально)

| Переменная | Назначение |
|------------|------------|
| `ML_API_KEY` | Секрет для заголовка `X-Api-Key` или `Authorization: Bearer …`. Пусто — проверка **отключена**, в лог один раз пишется предупреждение (только для dev). |
| `FOCUS_PRODUCTIVITY_MODEL_PATH` | Путь к `joblib` пайплайна продуктивности; пусто — `models/demo_productivity.joblib` от корня репо. |
| `FOCUS_NLP_MODEL_PATH` | Путь к `joblib` NLP-бандла; пусто — `models/demo_nlp.joblib`. |
| `CORS_ORIGINS` | Через запятую, например `http://localhost:3000`. Пусто — **CORS не подключается**. |
| `LOG_LEVEL` | Уровень логирования, по умолчанию `INFO`. |

Пример с ключом в PowerShell перед запуском:

```powershell
$env:ML_API_KEY = "dev-secret"
uvicorn app.main:app --reload --host 127.0.0.1 --port 8080
```

## Примеры curl

**Health (без ключа):**

```bash
curl -s http://127.0.0.1:8080/health
```

**Продуктивность** (`401`, если задан `ML_API_KEY` и ключ неверный):

```bash
curl -s -X POST http://127.0.0.1:8080/api/v1/predict/productivity ^
  -H "Content-Type: application/json" ^
  -H "X-Api-Key: your-secret" ^
  -d "{\"userId\":\"550e8400-e29b-41d4-a716-446655440000\",\"from\":\"2026-04-03T10:30:00\",\"to\":\"2026-04-03T14:00:00\",\"context\":{\"completedLast7d\":5,\"completedLast30d\":22,\"cancelledLast30d\":1,\"avgEstimatedMinutes\":45,\"avgActualMinutes\":50,\"actualMinutesKnownRatio\":0.7}}"
```

Поле **`context`** необязательно: пропущенные агрегаты на инференсе заполняются **медианой** обучающей выборки (SimpleImputer в пайплайне).

**Анализ заметки:**

```bash
curl -s -X POST http://127.0.0.1:8080/api/v1/analyze/note ^
  -H "Content-Type: application/json" ^
  -H "Authorization: Bearer your-secret" ^
  -d "{\"text\":\"Сегодня был продуктивный день, но устал к вечеру и отвлёкся на соцсети\",\"mood\":4,\"energy\":3}"
```

Опционально **`mood`** и **`energy`** — целые **от 1 до 5** (самооценка настроения и энергии): дополняют факторы (`tired` / `stressed` / `productive` по порогам) и усредняются с текстовой тональностью в `sentimentScore`.

Ответы сериализуются с **camelCase** (`slotStart`, `extractedFactors`, `sentimentScore`).

## Docker

Сборка и запуск (из корня репозитория):

```bash
docker build -t focus-ml:latest .
docker run --rm -p 8080:8080 -e ML_API_KEY=dev-secret focus-ml:latest
```

С хоста API доступен по **`http://127.0.0.1:8080`** (порт **8080** сопоставлен с контейнером флагом `-p 8080:8080`).

Без `ML_API_KEY` контейнер тоже стартует; в логах будет предупреждение о отключенной проверке.

## Ошибки

- **422** — тело не прошло валидацию Pydantic (неверный UUID, формат дат и т.д.).
- **401** — для `/api/v1/...` при неверном или отсутствующем ключе, если `ML_API_KEY` задан.
- **500** — тело `{"detail":"Internal server error"}` без traceback.

## Вызов из ASP.NET Core (концептуально)

1. `HttpClient` + `JsonSerializerOptions` с `PropertyNamingPolicy = JsonNamingPolicy.CamelCase` (по умолчанию в `System.Text.Json` для свойств в camelCase совпадает с контрактом).
2. DTO ответа продуктивности: `List<SlotDto>` где `SlotDto` имеет `DateTimeOffset SlotStart` и `double Score`.
3. Маппинг в словарь «начало часа → score»:

```csharp
var map = response.Scores.ToDictionary(s => s.SlotStart, s => s.Score);
// либо нормализовать ключ к UTC и обрезать до часа на стороне .NET, если нужна строгая согласованность
```

Убедитесь, что десериализация ISO-8601 включена (`JsonSerializerOptions` по умолчанию парсит `DateTimeOffset`).

## Демо-датасет и переобучение

Синтетика под ВКР (seed фиксирован в скрипте):

```bash
python scripts/generate_demo_dataset.py
python scripts/train_demo_models.py
```

Появятся `data/demo/*.csv` и `models/demo_*.joblib`. Сервис по умолчанию грузит эти файлы; Docker копирует каталог `models/`.

Дальнейшая замена: обучите свои модели, сохраните в тот же формат (`Pipeline` с `predict_proba` для продуктивности; NLP — dict с `vectorizer`, `clf`, `sentiment_reg`, `factor_names`, `threshold`) или добавьте новый класс в `app/ml/` и зарегистрируйте в `app/api/deps.py`.

## API (кратко)

| Метод | Путь | Auth |
|--------|------|------|
| GET | `/health` | нет |
| GET | `/ready` | нет |
| POST | `/api/v1/predict/productivity` | ключ, если задан env |
| POST | `/api/v1/analyze/note` | ключ, если задан env |

Тела запросов/ответов — см. исходные схемы в `app/schemas/`.
