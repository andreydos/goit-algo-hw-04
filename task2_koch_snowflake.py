#!/usr/bin/env python3
"""
Візуалізація сніжинки Коха за допомогою рекурсії (модуль turtle).
"""

from __future__ import annotations

import argparse
import math
import turtle


def koch_curve(t: turtle.Turtle, length: float, level: int) -> None:
    """Малює криву Коха; level - рівень рекурсії (0: один відрізок)."""
    if level == 0:
        t.forward(length)
        return
    segment = length / 3
    koch_curve(t, segment, level - 1)
    t.left(60)
    koch_curve(t, segment, level - 1)
    t.right(120)
    koch_curve(t, segment, level - 1)
    t.left(60)
    koch_curve(t, segment, level - 1)


def koch_snowflake(t: turtle.Turtle, side: float, level: int) -> None:
    """Сніжинка Коха: три сторони рівностороннього трикутника з кривими Коха."""
    for _ in range(3):
        koch_curve(t, side, level)
        t.right(120)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Сніжинка Коха: рекурсивний фрактал (модуль turtle)."
    )
    parser.add_argument(
        "-l",
        "--level",
        type=int,
        default=3,
        metavar="N",
        help="Рівень рекурсії (0 - трикутник без виступів; типово 3). "
        "Більший рівень дає дрібнішу «сніжинку», але довше малюється.",
    )
    parser.add_argument(
        "--size",
        type=float,
        default=400.0,
        help="Довжина сторони зовнішнього трикутника у пікселях",
    )
    args = parser.parse_args()
    if args.level < 0:
        raise SystemExit("рівень рекурсії має бути >= 0")

    screen = turtle.Screen()
    screen.title("Сніжинка Коха")
    screen.bgcolor("#0a1628")
    screen.setup(width=900, height=700)

    t = turtle.Turtle()
    t.speed(0)
    t.hideturtle()
    t.pencolor("#7ec8e3")
    t.pensize(2)

    # Центрування: початок зліва внизу відносно центру
    height = args.size * math.sqrt(3) / 2
    t.penup()
    t.goto(-args.size / 2, height / 3)
    t.setheading(0)
    t.pendown()

    koch_snowflake(t, args.size, args.level)
    screen.exitonclick()


if __name__ == "__main__":
    main()
