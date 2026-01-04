#!/usr/bin/env python3
from .engine import DatabaseEngine


def main():
    """Основная функция приложения."""
    engine = DatabaseEngine()
    engine.run()


if __name__ == "__main__":
    main()