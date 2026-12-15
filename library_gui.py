import tkinter as tk #this is the gui for the library management system. 
from tkinter import messagebox, simpledialog, ttk #this is used for message boxes, simple dialogs, and themed widgets in the tkinter gui.
from typing import Callable, List, Tuple #this is used for type hinting in the LibraryGUI class.

from library_manager import LibraryManager # this is the library manager class that handles the logic for managing books, members, and circulation in the library system.


class LibraryGUI:
    """Nested menu system with centered button columns for main and sub-menus.""" #this class represents the graphical user interface (GUI) for the library management system.

    GENRES = ["Classic Literature", "Dystopian Fiction", "Fantasy", "History", "Mystery", "Non-Fiction", "Science Fiction", "Technology"] #this is a list of predefined genres that can be used when adding or updating books in the library system.

    def __init__(self, root: tk.Tk, mgr: LibraryManager): #this is the constructor method for the LibraryGUI class. 
        self.__root, self.__mgr = root, mgr
        self.__root.title("Library Management System")
        self.__root.geometry("440x440")

        menu_frame = tk.Frame(root)
        menu_frame.place(relx=0.5, rely=0.5, anchor="center")

        tk.Label(menu_frame, text="Library Management System", font=("TkDefaultFont", 13, "bold")).pack(pady=(0, 16)) #this creates a label widget in the menu frame with the text "Library Management System".

        main_buttons = [ #this is a list of tuples representing the main menu buttons in the library management system GUI. 
            ("Manage Books", self.__open_books_menu, "#1565C0"),
            ("Manage Members", self.__open_members_menu, "#2E7D32"),
            ("(Borrow / Return)", self.__open_circulation_menu, "#00695C"),
            ("Waitlist Management", self.__open_waitlist_menu, "#6A1B9A"),
            ("Data Analytics (Most Borrowed)", self.__open_analytics_window, "#EF6C00"),
        ]

        for text, command, color in main_buttons: # this loop iterates over the main_buttons list, unpacking each tuple into text, command, and color variables.
            tk.Button(
                menu_frame, text=text, command=command,
                bg=color, fg="white", font=("TkDefaultFont", 10, "bold"),
                width=32, pady=7, cursor="hand2"
            ).pack(pady=5)

    def __new_window(self, title: str, size: str) -> tk.Toplevel: #this method creates a new top-level window (Toplevel) in the Tkinter GUI with the specified title and size.
        win = tk.Toplevel(self.__root)
        win.title(title)
        win.geometry(size)
        win.configure(padx=12, pady=12)
        win.grab_set()
        return win

    def __make_menu_window(self, title: str, buttons: List[Tuple[str, Callable, str]]) -> None: #this method creates a sub-menu window with a centered column of action buttons.
        """Helper to create a sub-menu window with a centered column of action buttons."""
        win = self.__new_window(title, "380x320")
        frame = tk.Frame(win)
        frame.place(relx=0.5, rely=0.5, anchor="center")
        for text, cmd, color in buttons:
            tk.Button(
                frame, text=text, command=cmd,
                bg=color, fg="white", font=("TkDefaultFont", 10, "bold"),
                width=28, pady=6, cursor="hand2"
            ).pack(pady=5)

    def __make_table(self, parent: tk.Widget, cols: Tuple[str, ...], widths: Tuple[int, ...]) -> ttk.Treeview: # this method creates a table (Treeview) widget in the Tkinter GUI with specified columns and widths.
        frame = tk.Frame(parent)
        frame.pack(fill="both", expand=True)
        tree = ttk.Treeview(frame, columns=cols, show="headings", selectmode="browse")
        for c, w in zip(cols, widths):
            tree.heading(c, text=c)
            tree.column(c, width=w, anchor="center" if w <= 130 else "w")
        sb = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=sb.set)
        tree.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")
        return tree

    # --- 1. Books Sub-Menu ---
    def __open_books_menu(self) -> None: #this method opens the "Manage Books" sub-menu window in the library management system GUI.
        self.__make_menu_window("Manage Books", [
            ("Add New Book", self.__dialog_add_book, "#2E7D32"),
            ("Search / View Catalog", self.__open_search_window, "#1565C0"),
            ("Update Book Details", self.__dialog_update_book, "#0277BD"),
            ("Delete Book Record", self.__dialog_delete_book, "#C62828"),
        ])

    def __dialog_add_book(self) -> None: #this method creates a dialog window for adding a new book to the library system. 
        dlg = self.__new_window("Add Book", "340x240")
        fields = {}
        for r, lbl in enumerate(("Title", "Author", "ISBN")):
            tk.Label(dlg, text=f"{lbl}:").grid(row=r, column=0, sticky="w", padx=8, pady=6)
            e = tk.Entry(dlg, width=24); e.grid(row=r, column=1, padx=8, pady=6)
            fields[lbl] = e
        tk.Label(dlg, text="Genre:").grid(row=3, column=0, sticky="w", padx=8, pady=6)
        genre_cb = ttk.Combobox(dlg, values=self.GENRES, width=21); genre_cb.grid(row=3, column=1, padx=8, pady=6)

        def save(): #this function is called when the "Save Book" button is clicked in the add book dialog.
            try:
                self.__mgr.add_book(fields["Title"].get(), fields["Author"].get(), fields["ISBN"].get(), genre_cb.get())
                messagebox.showinfo("Success", "Book added successfully!", parent=dlg)
                dlg.destroy()
            except Exception as err:
                messagebox.showerror("Error", str(err), parent=dlg)
        tk.Button(dlg, text="Save Book", bg="#2E7D32", fg="white", command=save).grid(row=4, column=1, sticky="e", padx=8, pady=8)

    def __open_search_window(self) -> None: #this method opens a search window for browsing the book catalog. 
        win = self.__new_window("Search Book Catalog", "820x420")
        bar = tk.Frame(win); bar.pack(fill="x", pady=(0, 10))
        tk.Label(bar, text="Filter By:").pack(side="left")
        field_cb = ttk.Combobox(bar, values=["All Fields", "Title", "Author", "ISBN", "Genre", "Availability"], state="readonly", width=14)
        field_cb.set("All Fields"); field_cb.pack(side="left", padx=6)
        q_entry = tk.Entry(bar, width=30); q_entry.pack(side="left", padx=6)

        tree = self.__make_table(win, ("ISBN", "Title", "Author", "Genre", "Availability"), (130, 230, 170, 140, 110))

        def run_search(*_): #this function is called whenever the search query or filter field changes.
            tree.delete(*tree.get_children())
            for b in self.__mgr.search_books(q_entry.get(), field_cb.get()):
                tree.insert("", "end", values=(b.isbn, b.title, b.author, b.genre, b.status))

        field_cb.bind("<<ComboboxSelected>>", run_search)
        q_entry.bind("<KeyRelease>", run_search)
        run_search()

    def __dialog_update_book(self) -> None: #this method creates a dialog window for updating the details of an existing book in the library system.
        isbn = simpledialog.askstring("Update Book", "Enter ISBN of book to update:", parent=self.__root)
        if not isbn: return
        try:
            book = self.__mgr.get_book(isbn)
            dlg = self.__new_window(f"Update Book: {isbn}", "340x200")
            f = {}
            for r, (lbl, val) in enumerate([("Title", book.title), ("Author", book.author), ("Genre", book.genre)]):
                tk.Label(dlg, text=lbl).grid(row=r, column=0, padx=8, pady=6)
                w = ttk.Combobox(dlg, values=self.GENRES, width=23) if lbl == "Genre" else tk.Entry(dlg, width=26)
                w.insert(0, val); w.grid(row=r, column=1, padx=8, pady=6)
                f[lbl] = w
            def save(): #this function is updates the books details when the "Save Changes" button is clicked in the update book dialog.
                try:
                    self.__mgr.update_book(isbn, f["Title"].get(), f["Author"].get(), f["Genre"].get())
                    messagebox.showinfo("Success", "Book updated!", parent=dlg)
                    dlg.destroy()
                except Exception as err:
                    messagebox.showerror("Error", str(err), parent=dlg)
            tk.Button(dlg, text="Save Changes", bg="#1565C0", fg="white", command=save).grid(row=3, column=1, sticky="e", padx=8, pady=8)
        except Exception as err:
            messagebox.showerror("Error", str(err))

    def __dialog_delete_book(self) -> None: #this method creates a dialog window for deleting a book record from the library system.
        isbn = simpledialog.askstring("Delete Book", "Enter ISBN to delete:", parent=self.__root)
        if not isbn: return
        try:
            if messagebox.askyesno("Confirm", f"Delete book ISBN {isbn}?", parent=self.__root):
                self.__mgr.delete_book(isbn)
                messagebox.showinfo("Deleted", "Book deleted successfully.")
        except Exception as err:
            messagebox.showerror("Error", str(err))

    # --- 2. Members Sub-Menu ---
    def __open_members_menu(self) -> None: #this method opens the "Manage Members" sub-menu window in the library management system GUI.
        self.__make_menu_window("Manage Members", [
            ("Register New Member", self.__dialog_add_member, "#2E7D32"),
            ("View Members Directory", self.__open_members_directory, "#1565C0"),
            ("Update Member", self.__dialog_update_member, "#0277BD"),
            ("Add / Pay Fines", self.__dialog_fines, "#EF6C00"),
            ("Delete Member Record", self.__dialog_delete_member, "#C62828"),
        ])

    def __dialog_add_member(self) -> None: #this method creates a dialog window for registering a new member in the library system.
        dlg = self.__new_window("Register Member", "340x200")
        tk.Label(dlg, text="Member ID:").grid(row=0, column=0, sticky="w", padx=8, pady=6)
        m_id = tk.Entry(dlg, width=22); m_id.grid(row=0, column=1, padx=8, pady=6)
        tk.Label(dlg, text="Full Name:").grid(row=1, column=0, sticky="w", padx=8, pady=6)
        m_name = tk.Entry(dlg, width=22); m_name.grid(row=1, column=1, padx=8, pady=6)

        def save(): #this function is called when the "Register" button is clicked in the add member dialog.
            try:
                self.__mgr.add_member(m_id.get(), m_name.get())
                messagebox.showinfo("Success", "Member registered!", parent=dlg)
                dlg.destroy()
            except Exception as err:
                messagebox.showerror("Error", str(err), parent=dlg)
        tk.Button(dlg, text="Register", bg="#2E7D32", fg="white", command=save).grid(row=2, column=1, sticky="e", padx=8, pady=8)

    def __open_members_directory(self) -> None: #this method opens the "Members Directory" window in the library management system.
        win = self.__new_window("Members Directory", "800x400")
        bar = tk.Frame(win); bar.pack(fill="x", pady=(0, 8))
        tk.Label(bar, text="Search:").pack(side="left")
        q_entry = tk.Entry(bar, width=25); q_entry.pack(side="left", padx=6)

        tree = self.__make_table(win, ("ID", "Name", "Books Borrowed", "Fines (£)"), (110, 200, 370, 100))

        def refresh(*_): #this function is called whenever the search query changes.
            tree.delete(*tree.get_children())
            for m in self.__mgr.search_members(q_entry.get()):
                tree.insert("", "end", values=(m.member_id, m.name, m.borrowed_text, f"£{m.fines:.2f}"))
        q_entry.bind("<KeyRelease>", refresh)
        refresh()

    def __dialog_update_member(self) -> None: #this method creates a dialog window for updating the name of an existing member in the library system.
        mid = simpledialog.askstring("Update Member", "Enter Member ID:", parent=self.__root)
        if not mid: return
        try:
            m = self.__mgr.get_member(mid)
            new_n = simpledialog.askstring("Update Member", "New Name:", initialvalue=m.name, parent=self.__root)
            if new_n is not None:
                self.__mgr.update_member(mid, new_n)
                messagebox.showinfo("Success", "Member name updated.")
        except Exception as err:
            messagebox.showerror("Error", str(err))

    def __dialog_fines(self) -> None: #this method creates a dialog window for managing fines for a member in the library system.
        mid = simpledialog.askstring("Manage Fines", "Enter Member ID:", parent=self.__root)
        if not mid: return
        try:
            m = self.__mgr.get_member(mid)
            dlg = self.__new_window(f"Fines: {mid} ({m.name})", "320x160")
            tk.Label(dlg, text=f"Current Balance: £{m.fines:.2f}", font=("TkDefaultFont", 10, "bold")).pack(pady=6)
            amt = simpledialog.askfloat("Amount", "Enter amount (£):", minvalue=0.01, parent=dlg)
            if amt is not None:
                def pay(is_p): #this function is called when the "Add Fine" or "Pay Fine" button is clicked in the fines dialog.
                    try:
                        self.__mgr.adjust_fine(mid, amt, is_p)
                        messagebox.showinfo("Success", "Fine adjusted.", parent=dlg)
                        dlg.destroy()
                    except Exception as err:
                        messagebox.showerror("Error", str(err), parent=dlg)
                tk.Button(dlg, text="Add Fine", bg="#EF6C00", fg="white", width=14, command=lambda: pay(False)).pack(side="left", padx=15, pady=10)
                tk.Button(dlg, text="Pay Fine", bg="#00695C", fg="white", width=14, command=lambda: pay(True)).pack(side="right", padx=15, pady=10)
        except Exception as err:
            messagebox.showerror("Error", str(err))

    def __dialog_delete_member(self) -> None: #this method creates a dialog window for deleting an existing member from the library system.
        mid = simpledialog.askstring("Delete Member", "Enter Member ID to delete:", parent=self.__root)
        if not mid: return
        try:
            if messagebox.askyesno("Confirm", f"Delete member {mid}?", parent=self.__root):
                self.__mgr.delete_member(mid)
                messagebox.showinfo("Deleted", "Member deleted successfully.")
        except Exception as err:
            messagebox.showerror("Error", str(err))

    # --- 3. Circulation Sub-Menu ---
    def __open_circulation_menu(self) -> None: #this method opens the "Circulation" sub-menu in the library management system.
        self.__make_menu_window("Circulation", [
            ("Borrow a Book", self.__open_borrow_window, "#1565C0"),
            ("Return a Book", self.__open_return_window, "#2E7D32"),
            ("View Active Loans", self.__open_loans_window, "#37474F"),
        ])

    def __open_borrow_window(self) -> None: #this method opens the "Borrow a Book" window in the library management system.
        win = self.__new_window("Borrow a Book", "420x220")
        tk.Label(win, text="Select Member:").pack(anchor="w", pady=(4, 2))
        m_cb = ttk.Combobox(win, state="readonly", width=45, values=[f"{m.member_id} - {m.name}" for m in self.__mgr.search_members()])
        m_cb.pack(pady=(0, 10))

        tk.Label(win, text="Select Available Book:").pack(anchor="w", pady=(4, 2))
        b_cb = ttk.Combobox(win, state="readonly", width=45, values=[f"{b.isbn} - {b.title}" for b in self.__mgr.search_books("Available", "Availability")])
        b_cb.pack(pady=(0, 15))

        def confirm(): #this method is called when the "Confirm Borrow" button is clicked in the borrow book window.
            try:
                if not (m_cb.get() and b_cb.get()): raise ValueError("Select both member and book.")
                self.__mgr.borrow_book(m_cb.get().split(" - ")[0], b_cb.get().split(" - ")[0])
                messagebox.showinfo("Success", "Book borrowed successfully!", parent=win)
                win.destroy()
            except Exception as err:
                messagebox.showerror("Error", str(err), parent=win)
        tk.Button(win, text="Confirm Borrow", bg="#00695C", fg="white", font=("TkDefaultFont", 10, "bold"), command=confirm).pack(pady=5)

    def __open_return_window(self) -> None: #this method opens the "Return a Book" window in the library management system.
        win = self.__new_window("Return a Book", "680x380")
        tk.Label(win, text="Select an active loan below to return:", font=("TkDefaultFont", 9, "bold")).pack(anchor="w", pady=(0, 6))
        tree = self.__make_table(win, ("Member ID", "Member Name", "ISBN", "Book Title"), (100, 180, 130, 230))

        def refresh(): #this function refreshes the list of active loans displayed in the return book window.
            tree.delete(*tree.get_children())
            for row in self.__mgr.get_loans(): tree.insert("", "end", values=row)

        def confirm(): #this function is called when the "Return Selected Book" button is clicked in the return book window.
            sel = tree.selection()
            if not sel: return messagebox.showwarning("Select", "Select a loan row first.", parent=win)
            vals = tree.item(sel[0])["values"]
            try:
                nxt = self.__mgr.return_book(str(vals[0]), str(vals[2]))
                if nxt:
                    messagebox.showinfo("Auto-Assigned", f"Returned & auto-assigned to waitlisted member:\n{nxt.name} ({nxt.member_id})!", parent=win)
                else:
                    messagebox.showinfo("Returned", "Book returned and is now Available.", parent=win)
                refresh()
            except Exception as err:
                messagebox.showerror("Error", str(err), parent=win)

        tk.Button(win, text="Return Selected Book", bg="#2E7D32", fg="white", font=("TkDefaultFont", 10, "bold"), command=confirm).pack(pady=(10, 0))
        refresh()

    def __open_loans_window(self) -> None: #this method opens the "Active Loans Directory" window in the library management system.
        win = self.__new_window("Active Loans Directory", "680x380")
        tree = self.__make_table(win, ("Member ID", "Member Name", "ISBN", "Book Title"), (100, 180, 130, 230))
        for row in self.__mgr.get_loans(): tree.insert("", "end", values=row)

    # --- 4. Waitlist Sub-Menu ---
    def __open_waitlist_menu(self) -> None: #this method opens the "Waitlist" sub-menu in the library management system.
        self.__make_menu_window("Waitlist Management", [
            ("Join Book Waitlist", self.__dialog_join_waitlist, "#6A1B9A"),
            ("View Active Waitlists", self.__open_waitlists_directory, "#7B1FA2"),
        ])

    def __dialog_join_waitlist(self) -> None: #this method creates a dialog window for joining a book's waitlist in the library system.
        win = self.__new_window("Join Waitlist", "420x220")
        tk.Label(win, text="Select Member:").pack(anchor="w", pady=(4, 2))
        m_cb = ttk.Combobox(win, state="readonly", width=45, values=[f"{m.member_id} - {m.name}" for m in self.__mgr.search_members()])
        m_cb.pack(pady=(0, 10))

        tk.Label(win, text="Select Checked-Out Book:").pack(anchor="w", pady=(4, 2))
        b_cb = ttk.Combobox(win, state="readonly", width=45, values=[f"{b.isbn} - {b.title}" for b in self.__mgr.search_books("Checked Out", "Availability")])
        b_cb.pack(pady=(0, 15))

        def confirm(): #this function is called when the "Confirm Join" button is clicked in the join waitlist window.
            try:
                if not (m_cb.get() and b_cb.get()): raise ValueError("Select both member and book.")
                pos = self.__mgr.join_waitlist(m_cb.get().split(" - ")[0], b_cb.get().split(" - ")[0])
                messagebox.showinfo("Waitlist", f"Added to waitlist at Position #{pos}.", parent=win)
                win.destroy()
            except Exception as err:
                messagebox.showerror("Error", str(err), parent=win)
        tk.Button(win, text="Confirm Join", bg="#6A1B9A", fg="white", font=("TkDefaultFont", 10, "bold"), command=confirm).pack(pady=5)

    def __open_waitlists_directory(self) -> None: #this method opens the "Active Waitlists" window in the library management system.
        win = self.__new_window("Active Waitlists", "740x380")
        tree = self.__make_table(win, ("ISBN", "Book Title", "Queue #", "Member ID", "Member Name"), (125, 240, 75, 100, 180))

        def refresh(): #this function refreshes the list of active waitlists displayed in the waitlists directory window.
            tree.delete(*tree.get_children())
            for row in self.__mgr.get_waitlists(): tree.insert("", "end", values=row)

        def remove(): #this function is called when the "Remove Selected from Queue" button is clicked in the waitlists directory window.
            sel = tree.selection()
            if not sel: return messagebox.showwarning("Select", "Select a queue entry first.", parent=win)
            vals = tree.item(sel[0])["values"]
            try:
                self.__mgr.leave_waitlist(str(vals[3]), str(vals[0]))
                refresh()
            except Exception as err:
                messagebox.showerror("Error", str(err), parent=win)

        tk.Button(win, text="Remove Selected from Queue", bg="#C62828", fg="white", command=remove).pack(anchor="e", pady=(6, 0))
        refresh()

    # --- 5. Analytics ---
    def __open_analytics_window(self) -> None: #this method opens the "Analytics" window in the library management system.
        win = self.__new_window("Most Borrowed Books (Analytics)", "860x420")
        left = tk.Frame(win); left.pack(side="left", fill="both", expand=True, padx=(0, 6))
        tk.Label(left, text="Most Borrowed Leaderboard", font=("TkDefaultFont", 10, "bold")).pack(anchor="w", pady=(0, 6))
        tree = self.__make_table(left, ("Rank", "Title", "Author", "Genre", "Borrows", "Share %"), (45, 160, 115, 105, 65, 65))

        ranked = self.__mgr.get_most_borrowed()
        for rank, b, pct in ranked:
            tree.insert("", "end", values=(rank, b.title, b.author, b.genre, b.borrow_count, f"{pct}%"))

        right = tk.LabelFrame(win, text="Top Borrowed Chart", padx=8, pady=8)
        right.pack(side="right", fill="both", expand=True, padx=(6, 0))
        canvas = tk.Canvas(right, bg="white", width=310)
        canvas.pack(fill="both", expand=True)

        def draw(_=None): #this function is called whenever the canvas is resized or needs to be redrawn. 
            canvas.delete("all")
            top = ranked[:6]
            max_b = max((b.borrow_count for _, b, _ in top), default=0)
            w = max(canvas.winfo_width() - 160, 60)
            for idx, (rank, b, _) in enumerate(top):
                y = 20 + idx * 42
                canvas.create_text(10, y + 10, anchor="w", text=f"#{rank} {b.title[:16]}", font=("TkDefaultFont", 8))
                bar_w = int((b.borrow_count / max_b) * w) if max_b else 0
                if bar_w > 0:
                    canvas.create_rectangle(125, y, 125 + bar_w, y + 20, fill="#EF6C00", outline="")
                canvas.create_text(130 + bar_w, y + 10, anchor="w", text=str(b.borrow_count), font=("TkDefaultFont", 8, "bold"))
        canvas.bind("<Configure>", draw)
