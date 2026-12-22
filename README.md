# opencode-test

A tiny command-line to-do list app written in Python, built as a first test
project for OpenCode. It uses only the standard library.

## Usage

```bash
python3 todo.py add "Buy milk"
python3 todo.py add "Write a test app"
python3 todo.py list
python3 todo.py done 1
python3 todo.py remove 2
```

Tasks are stored in `todos.json` next to the script. Use `--file path.json` to
store them elsewhere.

## Tests

```bash
python3 -m unittest -v
```
