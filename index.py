import tkinter as tk
from tkinter import ttk
from tkinter import messagebox
import pyttsx3
import mysql.connector
from mysql.connector import Error

# Database connection
try:
    conn = mysql.connector.connect(
        host="localhost",
        database='Maypython',
        username='root',
        password="vikrant"
    )
    cursobj = conn.cursor()
    print("DB connected")
except Error as e:
    print(f"DB Error: {e}")
    conn = None

# TTS engine
speak = pyttsx3.init()

class RailwayApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Railway Management System")
        self.root.geometry("800x600")
        self.root.state("zoomed")
        
        # Style
        style = ttk.Style()
        style.theme_use('clam')
        style.configure('Title.TLabel', font=('Arial', 20, 'bold'))
        style.configure('Header.TLabel', font=('Arial', 12, 'bold'))
        style.configure('Custom.TButton', font=('Arial', 10))
        
        # Variables
        self.tno = tk.StringVar()
        self.tname = tk.StringVar()
        self.fno = tk.StringVar()
        self.dest = tk.StringVar()
        self.radio_value = tk.IntVar(value=0)
        
        self.tree = None
        self.status = None
        self.setup_ui()
    
    def clear_table(self):
        if hasattr(self, 'tree') and self.tree:
            for item in self.tree.get_children():
                self.tree.delete(item)
    
    def setup_ui(self):
        # Center frame
        main_frame = ttk.Frame(self.root, padding="20")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        
        # Title
        title = ttk.Label(main_frame, text="🚂 Railway Management System", style='Title.TLabel')
        title.grid(row=0, column=0, columnspan=3, pady=(0,30))
        
        # Input Frame
        input_frame = ttk.LabelFrame(main_frame, text="Train Details", padding="15")
        input_frame.grid(row=1, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0,20))
        input_frame.columnconfigure(1, weight=1)
        
        ttk.Label(input_frame, text="Platform No:").grid(row=0, column=0, sticky=tk.W, pady=5)
        ttk.Entry(input_frame, textvariable=self.fno, width=20, font=('Arial', 10)).grid(row=0, column=1, sticky=(tk.W, tk.E), padx=(10,0), pady=5)
        
        ttk.Label(input_frame, text="Train No:").grid(row=1, column=0, sticky=tk.W, pady=5)
        tno_entry = ttk.Entry(input_frame, textvariable=self.tno, width=20, font=('Arial', 10))
        tno_entry.grid(row=1, column=1, sticky=(tk.W, tk.E), padx=(10,0), pady=5)
        tno_entry.bind('<KeyRelease>', self.on_train_no_change)
        
        ttk.Label(input_frame, text="Train Name:").grid(row=2, column=0, sticky=tk.W, pady=5)
        ttk.Entry(input_frame, textvariable=self.tname, width=20, font=('Arial', 10)).grid(row=2, column=1, sticky=(tk.W, tk.E), padx=(10,0), pady=5)
        
        ttk.Label(input_frame, text="Destination:").grid(row=3, column=0, sticky=tk.W, pady=5)
        ttk.Entry(input_frame, textvariable=self.dest, width=20, font=('Arial', 10)).grid(row=3, column=1, sticky=(tk.W, tk.E), padx=(10,0), pady=5)
        
        # Voice Selection
        voice_frame = ttk.Frame(input_frame)
        voice_frame.grid(row=4, column=0, columnspan=2, pady=10)
        ttk.Label(voice_frame, text="Announcement Voice:", font=('Arial', 10, 'bold')).pack(side=tk.LEFT)
        ttk.Radiobutton(voice_frame, text="Male", variable=self.radio_value, value=0).pack(side=tk.LEFT, padx=10)
        ttk.Radiobutton(voice_frame, text="Female", variable=self.radio_value, value=1).pack(side=tk.LEFT, padx=10)
        
        # Buttons Frame
        btn_frame = ttk.Frame(main_frame)
        btn_frame.grid(row=2, column=0, columnspan=3, pady=20)
        
        ttk.Button(btn_frame, text="🔊 Announce", command=self.announce, style='Custom.TButton', width=12).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="💾 Save/Update", command=self.save_update_record, style='Custom.TButton', width=12).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="🔍 Search", command=self.search_record, style='Custom.TButton', width=12).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="📋 Show All", command=self.show_all_records, style='Custom.TButton', width=12).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="✏️ Load", command=self.load_selected, style='Custom.TButton', width=12).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="🗑️ Delete", command=self.delete_selected, style='Custom.TButton', width=12).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="🗑️ Clear", command=self.clear_fields, style='Custom.TButton', width=12).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="❌ Exit", command=self.root.quit, style='Custom.TButton', width=12).pack(side=tk.LEFT, padx=5)
        
        # Table Frame
        table_frame = ttk.LabelFrame(main_frame, text="Records Table", padding="10")
        table_frame.grid(row=3, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(20,0))
        table_frame.columnconfigure(0, weight=1)
        table_frame.rowconfigure(0, weight=1)
        
        # Treeview table
        columns = ('Platform', 'Train No', 'Name', 'Destination')
        self.tree = ttk.Treeview(table_frame, columns=columns, show='headings', height=8)
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=150)
        self.tree.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        self.tree.bind('<<TreeviewSelect>>', self.on_tree_select)
        
        scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        
        # Status
        self.status = ttk.Label(main_frame, text="Ready", relief=tk.SUNKEN, anchor=tk.W)
        self.status.grid(row=4, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(20,0))

    def on_tree_select(self, event):
        selection = self.tree.selection()
        if selection:
            item = self.tree.item(selection[0])
            values = item['values']
            self.fno.set(values[0])
            self.tno.set(values[1])
            self.tname.set(values[2])
            self.dest.set(values[3])
            self.status['text'] = "Selected row loaded for editing"
        else:
            self.status['text'] = "No row selected"
    
    def announce(self):
        try:
            # Digit to word for train number
            digit_words = {
                '0': 'zero', '1': 'one', '2': 'two', '3': 'three', '4': 'four',
                '5': 'five', '6': 'six', '7': 'seven', '8': 'eight', '9': 'nine'
            }
            train_digits = ' '.join(digit_words.get(d, d) for d in self.tno.get())
            
            vc = self.radio_value.get()
            voices = speak.getProperty('voices')
            speak.setProperty('voice', voices[vc].id)
            speak.setProperty('volume', 1.0)
            speak.setProperty('rate', 160)
            announcement = f"May I have your attention please. Train name {self.tname.get()}. Train number {train_digits}. For {self.dest.get()}. Arriving on platform number {self.fno.get()}."
            speak.say(announcement)
            speak.runAndWait()
            self.status['text'] = "Announcement played"
        except Exception as e:
            messagebox.showerror("Error", f"Announcement failed: {e}")
            self.status['text'] = "Announcement error"
    
    def save_update_record(self):
        if not conn:
            messagebox.showerror("DB Error", "Database not connected")
            return
        
        # Validation
        if not all([self.fno.get().strip(), self.tno.get().strip(), self.tname.get().strip(), self.dest.get().strip()]):
            messagebox.showwarning("Validation Error", "All fields are required. Please fill all details.")
            self.status['text'] = "Validation failed"
            return
        
        try:
            # Check if record exists
            check_qry = "SELECT fno FROM traintble WHERE tno = %s"
            cursobj.execute(check_qry, (self.tno.get(),))
            exists = cursobj.fetchone()
            
            if exists:
                # Update
                upd_qry = "UPDATE traintble SET fno=%s, tname=%s, destination=%s WHERE tno=%s"
                cursobj.execute(upd_qry, (self.fno.get(), self.tname.get(), self.dest.get(), self.tno.get()))
                messagebox.showinfo("Success", "Record updated")
                self.status['text'] = "Record updated"
            else:
                # Insert new
                inst_qry = "INSERT INTO traintble (fno, tno, tname, destination) VALUES (%s, %s, %s, %s)"
                cursobj.execute(inst_qry, (self.fno.get(), self.tno.get(), self.tname.get(), self.dest.get()))
                messagebox.showinfo("Success", "Record saved")
                self.status['text'] = "Record inserted"
            
            conn.commit()
            self.clear_fields()
        except Error as e:
            messagebox.showerror("DB Error", f"Operation failed: {e}")
            self.status['text'] = "Operation error"

    def on_train_no_change(self, event=None):
        tno_val = self.tno.get().strip()
        if not tno_val or not conn:
            return
        
        try:
            srh_qry = "SELECT fno, tname, destination FROM traintble WHERE tno = %s"
            cursobj.execute(srh_qry, (tno_val,))
            result = cursobj.fetchone()
            if result:
                self.fno.set(result[0])
                self.tname.set(result[1])
                self.dest.set(result[2])
                self.status['text'] = f"Auto-filled details for train {tno_val}. Ready to announce."
            else:
                self.status['text'] = f"No train found with number {tno_val}"
        except Error as e:
            self.status['text'] = f"Auto-fill error: {e}"



    def search_record(self):
        if not conn:
            messagebox.showerror("DB Error", "Database not connected")
            return
        self.clear_table()
        try:
            srh_qry = "SELECT * FROM traintble WHERE tno = %s"
            cursobj.execute(srh_qry, (self.tno.get(),))
            results = cursobj.fetchall()
            for row in results:
                self.tree.insert('', tk.END, values=(row[0], row[1], row[2], row[3]))
            self.status['text'] = f"Found {len(results)} records"
        except Error as e:
            messagebox.showerror("Search Error", f"Search failed: {e}")
            self.status['text'] = "Search error"
    
    def show_all_records(self):
        if not conn:
            messagebox.showerror("DB Error", "Database not connected")
            return
        self.clear_table()
        try:
            qry = "SELECT * FROM traintble"
            cursobj.execute(qry)
            results = cursobj.fetchall()
            for row in results:
                self.tree.insert('', tk.END, values=(row[0], row[1], row[2], row[3]))
            self.status['text'] = f"Showing all {len(results)} records"
        except Error as e:
            messagebox.showerror("Error", f"Failed to fetch all records: {e}")
            self.status['text'] = "Show all error"

    def load_selected(self):
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning("No Selection", "Please select a row from the table first.")
            return
        
        item = self.tree.item(selection[0])
        values = item['values']
        self.fno.set(values[0])
        self.tno.set(values[1])
        self.tname.set(values[2])
        self.dest.set(values[3])
        self.status['text'] = "Loaded selected record for editing"

    def delete_selected(self):
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning("No Selection", "Please select a row from the table first.")
            return
        
        if messagebox.askyesno("Confirm Delete", "Delete selected record?"):
            try:
                values = self.tree.item(selection[0])['values']
                del_qry = "DELETE FROM traintble WHERE tno = %s"
                cursobj.execute(del_qry, (values[1],))
                conn.commit()
                self.tree.delete(selection[0])
                self.status['text'] = "Record deleted"
                self.clear_fields()
            except Error as e:
                messagebox.showerror("Delete Error", f"Delete failed: {e}")

    def clear_fields(self):
        self.fno.set("")
        self.tno.set("")
        self.tname.set("")
        self.dest.set("")
        self.clear_table()
        self.status['text'] = "Fields cleared"

if __name__ == "__main__":
    root = tk.Tk()
    app = RailwayApp(root)
    root.mainloop()


if conn and conn.is_connected():
    cursobj.close()
    conn.close()

