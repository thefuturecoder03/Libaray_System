import tkinter as tk #this library is used for creating the GUI.
from library_gui import LibraryGUI #this imports the LibraryGUI class from the library_gui module. 
from library_manager import LibraryManager #this imports the LibraryManager class from the library_manager module.


if __name__ == "__main__": #this checks to see if the script is being run as the main program.
    root = tk.Tk() #this creates the main application window using tkinter.
    LibraryGUI(root, LibraryManager()) #this initializes the LibraryGUI class.
    root.mainloop() #this starts the main event loop of the tkinter application.
