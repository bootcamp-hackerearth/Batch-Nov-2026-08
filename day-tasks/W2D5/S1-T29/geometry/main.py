
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from geometry import Circle, Rectangle, Triangle


shapes = [
    Circle(5),
    Rectangle(10, 4),
    Triangle(6, 8)
]

for shape in shapes:
    print(f"{shape.__class__.__name__} Area: {shape.area():.2f}")
