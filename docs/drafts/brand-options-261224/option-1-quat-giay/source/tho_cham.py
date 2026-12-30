"""Quạt Thở Chậm, the second kind: the same stroke and forms, its own sentence and name, on a quarter screen of the seal red.

Run with design_os_brand importable: python source/tho_cham.py
The words are drafts for the teacher. The printer may print the ground as a true 25 % screen of Yoga Son;
the file builds it from four process inks, because the tool writes no tint of a spot ink.
"""
from paper_fan import build

if __name__ == "__main__":
    build("fan-slow", ("fan-slow-leaf", "fan-slow-sleeve"), "peach", "Quạt cho mát, thở chậm lại.", "Quạt Thở Chậm", seed=12)
