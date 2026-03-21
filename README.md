# GigaChat CLI

Небольшой интерактивный CLI-клиент для общения с **GigaChat** из терминала. Поддерживает историю диалога, системный промпт, смену модели и температуры “на лету”.

## Требования

- Python 3.10+ (рекомендуется)
- Доступ/учётные данные для GigaChat

## Установка

Создайте и активируйте виртуальное окружение, затем установите зависимости:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Установка сертификатов

Для работы с GigaChat API установите сертификаты НУЦ Минцифры.

```bash
curl -k "https://gu-st.ru/content/lending/russian_trusted_root_ca_pem.crt" -w "\n" >> $(python -m certifi)
```

## Настройка доступа (credentials)

Скрипт берёт токен из переменной окружения `GIGACHAT_CREDENTIALS`.

Вариант 1 — через `.env` в корне проекта (подхватывается автоматически):

```bash
echo 'GIGACHAT_CREDENTIALS=ВАШ_ТОКЕН_ИЛИ_CREDENTIALS' > .env
```

Вариант 2 — экспорт в текущей сессии:

```bash
export GIGACHAT_CREDENTIALS="ВАШ_ТОКЕН_ИЛИ_CREDENTIALS"
```

## Запуск

```bash
python giga_cli.py
```

При старте CLI выводит баланс и ждёт ввод. Обычный текст отправляется в модель, а команды начинаются с `/`.

## Команды

- **`/model <name>`**: сменить модель (по умолчанию `GigaChat-2`)
- **`/temp <value>`**: установить температуру (float, по умолчанию `1.0`)
- **`/system <prompt>`**: задать системный промпт (сбрасывает историю)
- **`/reset`**: очистить историю диалога
- **`/quit`**: выход

## Примеры

```text
> /system Ты — строгий ревьюер Python-кода.
> Проверь этот фрагмент и предложи улучшения...
> /temp 0.3
> /model GigaChat-2
> /reset
> /quit
```
