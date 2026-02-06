# AML name screening against a watchlist you provide

Screen a name against your own list with aliases and a date-of-birth check, and see exactly why each hit scored what it did.

## What problem does this solve?

Screening is one of the steps in an eKYC flow that people build twice: once as a quick prototype and again when the vendor contract is signed. This is the prototype that is easy to reason about. You supply the list (an export from whichever source you are licensed to use), and every hit comes back with a score and a short explanation.

## Install and run

Needs Python 3.8 or newer and nothing else. From the repository folder:

```bash
cd aml-name-screening-python
python -m unittest discover -s tests
```

## Example

```python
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
```

Result:

```json
{
  "hits": [
    {
      "name": "Ivan Petrovich Petrov",
      "matched_on": "Ivan Petrovich Petrov",
      "score": 1.0,
      "reasons": [
        "date of birth matches"
      ],
      "list": "example-list"
    }
  ],
  "count": 1,
  "clear": false
}
```

Or from the command line:

```bash
python -m watchlist 'Ivan Petrov' '[{"name":"Ivan Petrovich Petrov","aliases":["Vanya Petrov"],"dob":"1970-03-04","list":"example-list"},{"name":"Jane Roe","aliases":[],"dob":null,"list":"example-list"}]' 0.88 '1970-03-04'
```

## Details

- Normalises names (accents, case, punctuation, titles) and compares each word and the whole name with Jaro-Winkler.
- Checks the main name and every alias on an entry and keeps the best score.
- If both sides have a date of birth, an exact match adds 0.05 to the score, and a year that is more than a year apart lowers it by ten percent.
- Returns hits at or above the threshold (0.88 by default), best first, each with the alias that matched and the reasons.

## API

- `screen_name(name, entries, threshold=0.88, dob=None)`

## Caveats

- No list ships with this. Use data you are entitled to use and keep it current.
- Fuzzy matching produces false positives by design. A human decision is expected for every hit.
- This is a learning and prototyping tool, not a compliance product, and it does not replace a screening vendor.

## Development

There are no test dependencies. Run `python -m unittest discover -s tests`; the cases are data in `tests/cases.json`, so adding one is a few lines of JSON.

## Related tools

Screening needs a trustworthy name and date of birth. FaceOnLive's ID document recognition SDK reads them from the document, and its liveness and face recognition SDKs confirm the person is present.

[FaceOnLive](https://faceonlive.com) · [GitHub](https://github.com/FaceOnLive)

## License

MIT, see [LICENSE](LICENSE).
