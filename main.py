import tkinter as tk

from library_gui import LibraryGUI
from library_manager import LibraryManager


if __name__ == "__main__":
    root = tk.Tk()
    LibraryGUI(root, LibraryManager())
    root.mainloop()
