import tempfile
import unittest
from pathlib import Path

from organizer import get_category, organize, plan_moves, undo


class OrganizerTest(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.folder = Path(temporary.name)

    def add(self, name, text=""):
        path = self.folder / name
        path.parent.mkdir(exist_ok=True)
        path.write_text(text)

    def files(self):
        """All visible files, as paths relative to the folder."""
        return sorted(
            path.relative_to(self.folder).as_posix()
            for path in self.folder.rglob("*")
            if path.is_file() and not path.name.startswith(".")
        )

    def test_category_ignores_upper_and_lower_case(self):
        self.assertEqual(get_category(Path("PHOTO.JPG")), "Images")
        self.assertEqual(get_category(Path("mystery.xyz")), "Other")
        self.assertEqual(get_category(Path("no_extension")), "Other")

    def test_files_are_sorted_into_folders(self):
        self.add("cat.png")
        self.add("notes.txt")
        organize(self.folder)
        self.assertEqual(self.files(), ["Documents/notes.txt", "Images/cat.png"])

    def test_existing_files_are_never_overwritten(self):
        self.add("Images/cat.png", "old")
        self.add("cat.png", "new")
        organize(self.folder)
        self.assertEqual((self.folder / "Images/cat.png").read_text(), "old")
        self.assertEqual((self.folder / "Images/cat (1).png").read_text(), "new")

    def test_hidden_files_and_folders_are_left_alone(self):
        self.add(".secret")
        self.add("Project/main.py")
        self.assertEqual(organize(self.folder), [])
        self.assertTrue((self.folder / ".secret").exists())
        self.assertEqual(self.files(), ["Project/main.py"])

    def test_file_named_like_a_category_is_left_alone(self):
        self.add("Images")
        self.add("Other")
        self.assertEqual(organize(self.folder), [])

    def test_planning_moves_nothing(self):
        self.add("cat.png")
        self.assertEqual(len(plan_moves(self.folder)), 1)
        self.assertEqual(self.files(), ["cat.png"])

    def test_undo_restores_everything(self):
        self.add("cat.png", "meow")
        self.add("notes.txt")
        organize(self.folder)
        organize(self.folder)  # Nothing left to do, so this must not lose the history
        self.assertEqual(undo(self.folder), 2)
        self.assertEqual(self.files(), ["cat.png", "notes.txt"])
        self.assertFalse((self.folder / "Images").exists())
        self.assertEqual(undo(self.folder), 0)

    def test_undo_does_not_overwrite_a_newer_file(self):
        self.add("cat.png", "old")
        organize(self.folder)
        self.add("cat.png", "newer")
        undo(self.folder)
        self.assertEqual((self.folder / "cat.png").read_text(), "newer")
        self.assertEqual((self.folder / "cat (1).png").read_text(), "old")


if __name__ == "__main__":
    unittest.main()
