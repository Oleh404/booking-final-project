# manage.py

#!/usr/bin/env python
"""
Утиліта командного рядка Django для адміністративних завдань.

Цей скрипт є основною точкою входу для взаємодії з Django-проєктом
через командний рядок. Він дозволяє виконувати такі завдання, як
запуск сервера розробки, застосування міграцій бази даних, створення
додатків та багато іншого.

Для отримання списку доступних команд виконайте:
    python manage.py help
"""
import os
import sys


def main():
    """
    Виконує адміністративні завдання Django.

    Встановлює змінну середовища 'DJANGO_SETTINGS_MODULE' для вказівки
    на файл налаштувань проєкту та намагається виконати команду,
    передану через аргументи командного рядка.

    Викликає ImportError, якщо Django не встановлено або недоступний.
    """
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'booking_copy.settings')
    try:
        from django.core.management import execute_from_command_line
    except ImportError as exc:
        raise ImportError(
            "Couldn't import Django. Are you sure it's installed and "
            "available on your PYTHONPATH environment variable? Did you "
            "forget to activate a virtual environment?"
        ) from exc
    execute_from_command_line(sys.argv)


if __name__ == '__main__':
    main()