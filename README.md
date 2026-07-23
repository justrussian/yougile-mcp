# YouGile MCP Server

[English](#english) · [Русский](#русский) · [Tool reference / Справочник инструментов](#tool-reference--справочник-инструментов)

An MCP server for YouGile REST API v2. It lets MCP-compatible assistants manage companies, users, departments, projects, boards, columns, tasks, stickers, chats, files, and webhooks.

The server exposes all 65 operations currently described by YouGile API v2 through 75 MCP tools, including convenience tools for task dates, comments, deadlines, time tracking, and sticker decoding.

## English

### Requirements

- Python 3.10+
- A YouGile account
- An MCP client such as Claude Desktop, Claude Code, Cline, or Continue

### Installation

```bash
git clone https://github.com/justrussian/yougile-mcp.git
cd yougile-mcp
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
python -m pip install -r requirements.txt
cp .env.example .env
```

Set `YOUGILE_COMPANY_ID` and `YOUGILE_API_KEY` in `.env`. An API key is preferred because it avoids sending account credentials through the MCP client.

If you do not have a key yet, start the server without credentials and call:

1. `get_companies(login, password)`
2. `create_api_key(login, password, company_id)`
3. Save the returned value as `YOUGILE_API_KEY`, then restart the MCP server.

The key is kept only in process memory unless you explicitly put it in your environment. The server does not write credentials to temporary files.

### MCP client configuration

Use the virtual environment's Python executable. Replace every `/absolute/path` placeholder.

```json
{
  "mcpServers": {
    "yougile": {
      "command": "/absolute/path/yougile-mcp/.venv/bin/python",
      "args": ["/absolute/path/yougile-mcp/run_server.py"],
      "cwd": "/absolute/path/yougile-mcp",
      "env": {
        "YOUGILE_COMPANY_ID": "00000000-0000-0000-0000-000000000000",
        "YOUGILE_API_KEY": "replace-with-your-api-key"
      }
    }
  }
}
```

On Windows, use paths such as `C:\\path\\to\\yougile-mcp\\.venv\\Scripts\\python.exe`.

### Usage examples

After the server is connected, ask your assistant:

- “List my YouGile projects and boards.”
- “Create a task named `Review release` in column `<column-id>`.”
- “Move task `<task-id>` to column `<column-id>`.”
- “Add an HTML comment to task `<task-id>`.”
- “Create a webhook for `task-created` events.”

Tool-call examples:

```json
{
  "title": "Review release",
  "column_id": "00000000-0000-0000-0000-000000000000",
  "description": "<b>Goal</b><br>Verify the release package."
}
```

```json
{
  "filename": "report.txt",
  "content_base64": "SGVsbG8sIFlvdUdpbGUh",
  "content_type": "text/plain"
}
```

File uploads use base64 input so the MCP server never receives permission to read arbitrary local paths. Decoded uploads are limited to 20 MiB.

### Configuration

| Variable | Required | Description |
|---|---:|---|
| `YOUGILE_COMPANY_ID` | Yes for authenticated tools | Company UUID associated with the API key |
| `YOUGILE_API_KEY` | Recommended | Existing YouGile API key |
| `YOUGILE_EMAIL` | Optional | Account email used only for automatic key bootstrap when no API key is configured |
| `YOUGILE_PASSWORD` | Optional | Account password paired with `YOUGILE_EMAIL`; prefer an API key |
| `YOUGILE_BASE_URL` | No | YouGile origin; default: `https://yougile.com` |
| `YOUGILE_TIMEOUT` | No | HTTP timeout in seconds; default: `30` |
| `YOUGILE_MAX_RETRIES` | No | Retries after network failures; default: `3` |
| `YOUGILE_SERVER_NAME` | No | MCP server display name |
| `YOUGILE_USER_CONTEXT` | No | Custom instructions returned by `get_user_context` |
| `YOUGILE_DEBUG` | No | Enable development mode; default: `false` |
| `YOUGILE_LOG_LEVEL` | No | Logging level; default: `INFO` |

If email/password bootstrap is enabled, the server reuses an existing account key when available and creates one only when necessary.

### Troubleshooting

- `No module named 'mcp'`: run the server with `.venv/bin/python`, not the system interpreter.
- `No module named 'src'`: run `run_server.py` from the repository root.
- HTTP 401: the API key or login credentials are invalid.
- HTTP 403: the key owner lacks permission for that YouGile object.
- HTTP 429: YouGile limits requests to 50 per minute per company.

Run a local smoke check:

```bash
python -m compileall -q src
python run_server.py
```

The second command starts a stdio server and waits for an MCP client; stop it with `Ctrl+C`.

## Русский

Это MCP-сервер для YouGile REST API v2. Он позволяет MCP-совместимому AI-помощнику работать с компаниями, сотрудниками, отделами, проектами, досками, колонками, задачами, стикерами, чатами, файлами и вебхуками.

Сервер покрывает все 65 операций текущего YouGile API v2 и предоставляет 75 MCP-инструментов, включая удобные операции для комментариев, дедлайнов, учёта времени и фильтрации задач по дате.

### Установка

```bash
git clone https://github.com/justrussian/yougile-mcp.git
cd yougile-mcp
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
python -m pip install -r requirements.txt
cp .env.example .env
```

Укажите в `.env` значения `YOUGILE_COMPANY_ID` и `YOUGILE_API_KEY`. API-ключ безопаснее логина и пароля: постоянные учётные данные не передаются через MCP-клиент.

Если ключа ещё нет:

1. Запустите сервер без учётных данных.
2. Вызовите `get_companies(login, password)`.
3. Вызовите `create_api_key(login, password, company_id)`.
4. Сохраните полученное значение в `YOUGILE_API_KEY` и перезапустите сервер.

Сервер не сохраняет ключи в `/tmp` или другие локальные файлы. Если для автоматической авторизации заданы email, пароль и ID компании, сервер сначала переиспользует существующий ключ и создаёт новый только при необходимости.

Пример настройки MCP-клиента приведён в английском разделе выше; замените абсолютные пути и плейсхолдеры своими значениями.

### Важные форматы

- `description` задач и текст комментариев лучше передавать в HTML: `<br>`, `<b>`, `<i>`.
- ID сообщений чата — не UUID, а неотрицательное целое число.
- Для создания группового чата `users` имеет вид `{"<user-id>": {"notified": true}}`.
- Файлы передаются как base64, декодированный размер ограничен 20 МиБ.
- Удаление большинства сущностей в YouGile выполняется мягко через поле `deleted`.

## Tool reference / Справочник инструментов

### Authentication / Авторизация

| Tool | Description / Описание |
|---|---|
| `get_companies` | List companies available to login credentials / Получить доступные компании |
| `create_api_key` | Create and activate an API key / Создать и активировать API-ключ |
| `list_api_keys` | List account API keys / Получить список ключей аккаунта |
| `delete_api_key` | Delete an API key / Удалить API-ключ |
| `get_user_context` | Return configured workflow context / Получить пользовательский контекст |

### Company and users / Компания и сотрудники

| Tool | Description / Описание |
|---|---|
| `get_company_details` | Get current company details / Получить данные компании |
| `update_company` | Update company settings / Изменить компанию |
| `list_users` | List company users / Получить сотрудников |
| `invite_user` | Invite a user / Пригласить сотрудника |
| `get_user` | Get a user by ID / Получить сотрудника по ID |
| `update_user` | Update a user / Изменить сотрудника |
| `remove_user` | Remove a user from the company / Удалить сотрудника из компании |

### Departments / Отделы

| Tool | Description / Описание |
|---|---|
| `list_departments` | List and filter departments / Получить и отфильтровать отделы |
| `create_department` | Create a department / Создать отдел |
| `get_department` | Get a department by ID / Получить отдел по ID |
| `update_department` | Update or soft-delete a department / Изменить или мягко удалить отдел |

### Projects and roles / Проекты и роли

| Tool | Description / Описание |
|---|---|
| `list_projects` | List projects / Получить проекты |
| `create_project` | Create a project / Создать проект |
| `get_project` | Get a project by ID / Получить проект по ID |
| `update_project` | Update a project / Изменить проект |
| `list_project_roles` | List project roles / Получить роли проекта |
| `create_project_role` | Create a project role / Создать роль проекта |
| `get_project_role` | Get a project role / Получить роль проекта |
| `update_project_role` | Update a project role / Изменить роль проекта |
| `delete_project_role` | Delete a project role / Удалить роль проекта |

### Boards and columns / Доски и колонки

| Tool | Description / Описание |
|---|---|
| `list_boards` | List and filter boards / Получить и отфильтровать доски |
| `create_board` | Create a board / Создать доску |
| `get_board` | Get a board by ID / Получить доску по ID |
| `update_board` | Update a board / Изменить доску |
| `list_columns` | List columns / Получить колонки |
| `create_column` | Create a column / Создать колонку |
| `get_column` | Get a column by ID / Получить колонку по ID |
| `update_column` | Update a column / Изменить колонку |

### Tasks / Задачи

| Tool | Description / Описание |
|---|---|
| `list_task_summaries` | List compact task records / Получить краткий список задач |
| `list_tasks` | List detailed tasks with filters / Получить задачи с фильтрами |
| `get_tasks_by_date` | Filter tasks by date, assignee, or creator / Отфильтровать задачи по дате и сотрудникам |
| `create_task` | Create a task / Создать задачу |
| `get_task` | Get a task by ID / Получить задачу по ID |
| `update_task` | Update a task / Изменить задачу |
| `delete_task` | Soft-delete a task / Мягко удалить задачу |
| `set_task_deadline` | Set a deadline sticker / Установить дедлайн |
| `set_task_time_tracking` | Set planned or actual time / Установить плановое или фактическое время |
| `set_task_custom_stickers` | Attach custom sticker states / Установить пользовательские стикеры |
| `remove_task_sticker` | Remove a built-in or custom sticker / Удалить стикер с задачи |
| `get_task_chat_subscribers` | List task chat subscribers / Получить подписчиков чата задачи |
| `update_task_chat_subscribers` | Replace task chat subscribers / Изменить подписчиков чата задачи |

### String and sprint stickers / Стикеры

| Tool | Description / Описание |
|---|---|
| `list_string_stickers` | List string stickers / Получить стикеры с состояниями |
| `create_string_sticker` | Create a string sticker / Создать стикер с состояниями |
| `get_string_sticker` | Get a string sticker / Получить стикер |
| `update_string_sticker` | Update or soft-delete a string sticker / Изменить или удалить стикер |
| `get_string_sticker_state` | Get a string sticker state / Получить состояние стикера |
| `create_string_sticker_state` | Create a string sticker state / Создать состояние стикера |
| `update_string_sticker_state` | Update or soft-delete a state / Изменить или удалить состояние |
| `list_sprint_stickers` | List sprint stickers / Получить стикеры спринтов |
| `create_sprint_sticker` | Create a sprint sticker / Создать стикер спринтов |
| `get_sprint_sticker` | Get a sprint sticker / Получить стикер спринтов |
| `update_sprint_sticker` | Update or soft-delete a sprint sticker / Изменить или удалить стикер спринтов |
| `get_sprint_sticker_state` | Get a sprint state / Получить состояние спринта |
| `create_sprint_sticker_state` | Create a sprint state / Создать состояние спринта |
| `update_sprint_sticker_state` | Update or soft-delete a sprint state / Изменить или удалить состояние спринта |
| `decode_task_stickers` | Resolve sticker/state IDs to readable data / Расшифровать ID стикеров и состояний |

### Chats and comments / Чаты и комментарии

| Tool | Description / Описание |
|---|---|
| `list_group_chats` | List group chats / Получить групповые чаты |
| `create_group_chat` | Create a group chat / Создать групповой чат |
| `get_group_chat` | Get a group chat / Получить групповой чат |
| `update_group_chat` | Update or soft-delete a group chat / Изменить или удалить групповой чат |
| `get_chat_messages` | Get chat history / Получить историю сообщений |
| `send_chat_message` | Send a message / Отправить сообщение |
| `get_chat_message` | Get a message by numeric ID / Получить сообщение по числовому ID |
| `update_chat_message` | Change label/reaction or soft-delete / Изменить метку, реакцию или удалить сообщение |
| `get_task_comments` | Alias for task chat history / Получить комментарии задачи |
| `add_task_comment` | Add a task comment / Добавить комментарий к задаче |

### Files and webhooks / Файлы и вебхуки

| Tool | Description / Описание |
|---|---|
| `upload_file` | Upload base64 content as multipart form data / Загрузить base64-файл через multipart |
| `list_webhooks` | List webhook subscriptions / Получить вебхуки |
| `create_webhook` | Create a webhook subscription / Создать вебхук |
| `update_webhook` | Update, disable, or soft-delete a webhook / Изменить, отключить или удалить вебхук |

## Development

```bash
python -m compileall -q src
uv run mcp dev src/server.py
```

The repository also includes MCP resources under `yougile://api/*` and workflow prompts for project setup, task creation, sprint planning, reports, onboarding, and retrospectives.

Original project: [justrussian/yougile-mcp](https://github.com/justrussian/yougile-mcp).
