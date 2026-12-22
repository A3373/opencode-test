"""Tests for todo.py — run with: python3 -m unittest -v"""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

import todo


class TodoTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.db = Path(self._tmp.name) / "todos.json"

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def test_add_and_list(self) -> None:
        task = todo.add_task(self.db, "Buy milk")
        self.assertEqual(task, {"id": 1, "text": "Buy milk", "done": False})
        todo.add_task(self.db, "Walk dog")
        tasks = todo.load_tasks(self.db)
        self.assertEqual([t["id"] for t in tasks], [1, 2])
        self.assertIn("[ ] Buy milk", todo.format_tasks(tasks))

    def test_complete(self) -> None:
        todo.add_task(self.db, "Write tests")
        self.assertTrue(todo.complete_task(self.db, 1))
        self.assertTrue(todo.load_tasks(self.db)[0]["done"])
        self.assertFalse(todo.complete_task(self.db, 99))

    def test_remove(self) -> None:
        todo.add_task(self.db, "One")
        todo.add_task(self.db, "Two")
        self.assertTrue(todo.remove_task(self.db, 1))
        self.assertEqual([t["text"] for t in todo.load_tasks(self.db)], ["Two"])
        self.assertFalse(todo.remove_task(self.db, 99))

    def test_ids_do_not_reuse_after_remove(self) -> None:
        todo.add_task(self.db, "One")
        todo.add_task(self.db, "Two")
        todo.remove_task(self.db, 2)
        task = todo.add_task(self.db, "Three")
        self.assertEqual(task["id"], 3)

    def test_empty_list_message(self) -> None:
        self.assertIn("No tasks yet", todo.format_tasks(todo.load_tasks(self.db)))

    def test_corrupt_file_is_treated_as_empty(self) -> None:
        self.db.write_text("not json", encoding="utf-8")
        self.assertEqual(todo.load_tasks(self.db), [])


if __name__ == "__main__":
    unittest.main()
