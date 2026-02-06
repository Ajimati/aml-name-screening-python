import pathlib
import sys

# lets `python examples/example.py` run from a fresh clone, no install needed
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

from watchlist import screen_name

result = screen_name(
    'Ivan Petrov',
    [{'name': 'Ivan Petrovich Petrov',
      'aliases': ['Vanya Petrov'],
      'dob': '1970-03-04',
      'list': 'example-list'},
     {'name': 'Jane Roe', 'aliases': [], 'dob': None, 'list': 'example-list'}],
    0.88,
    '1970-03-04',
)
print(result)
