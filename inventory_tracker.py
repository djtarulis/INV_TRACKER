import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import json
import os

class InventoryTracker:
    def __init__(self, root):
        self.root = root
        self.root.title("Inventory Tracking System")
        self.root.configure(bg='#2b2b2b')

        # Grid configuration: 6 rows, 20 columns, 2 slots per cell
        self.rows = 6
        self.columns = 20
        self.slots_per_cell = 2

        # Data storage: inventory[row][col][slot] = order_number
        self.inventory = self.create_empty_inventory()
        self.slot_entries = {}  # Store references to entry widgets

        self.data_file = "inventory_data.json"
        self.section_frames = {}  # Store section content frames for collapse/expand
        self.section_visible = {}  # Track visibility state

        self.setup_ui()
        self.load_data()

    def create_empty_inventory(self):
        """Create empty inventory structure."""
        return [[['' for _ in range(self.slots_per_cell)]
                 for _ in range(self.columns)]
                for _ in range(self.rows)]

    def setup_ui(self):
        """Set up the main UI components."""
        # Configure root grid weights
        self.root.grid_rowconfigure(0, weight=0)  # Title
        self.root.grid_rowconfigure(1, weight=0)  # Buttons
        self.root.grid_rowconfigure(2, weight=1)  # Grid area
        self.root.grid_columnconfigure(0, weight=1)

        # Title
        title_label = tk.Label(
            self.root,
            text="Inventory Tracking System",
            font=('Arial', 18, 'bold'),
            bg='#2b2b2b',
            fg='white'
        )
        title_label.grid(row=0, column=0, pady=10)

        # Button frame
        button_frame = tk.Frame(self.root, bg='#2b2b2b')
        button_frame.grid(row=1, column=0, pady=5)

        save_btn = tk.Button(
            button_frame,
            text="Save",
            command=self.save_data,
            bg='#4a90d9',
            fg='white',
            font=('Arial', 10, 'bold'),
            padx=20
        )
        save_btn.pack(side=tk.LEFT, padx=5)

        load_btn = tk.Button(
            button_frame,
            text="Load",
            command=self.load_data,
            bg='#5a9b5a',
            fg='white',
            font=('Arial', 10, 'bold'),
            padx=20
        )
        load_btn.pack(side=tk.LEFT, padx=5)

        clear_btn = tk.Button(
            button_frame,
            text="Clear All",
            command=self.clear_all,
            bg='#d94a4a',
            fg='white',
            font=('Arial', 10, 'bold'),
            padx=20
        )
        clear_btn.pack(side=tk.LEFT, padx=5)

        # Main container with scrollbar
        container = tk.Frame(self.root, bg='#2b2b2b')
        container.grid(row=2, column=0, sticky='nsew', padx=20, pady=10)
        container.grid_rowconfigure(0, weight=1)
        container.grid_columnconfigure(0, weight=1)

        # Canvas for scrolling
        self.canvas = tk.Canvas(container, bg='#2b2b2b', highlightthickness=0)
        scrollbar = ttk.Scrollbar(container, orient=tk.VERTICAL, command=self.canvas.yview)

        self.canvas.configure(yscrollcommand=scrollbar.set)

        scrollbar.grid(row=0, column=1, sticky='ns')
        self.canvas.grid(row=0, column=0, sticky='nsew')

        # Grid frame inside canvas
        self.grid_frame = tk.Frame(self.canvas, bg='#2b2b2b')
        self.canvas_window = self.canvas.create_window((0, 0), window=self.grid_frame, anchor='nw')

        # Configure scroll region and canvas width
        def configure_scroll(event):
            self.canvas.configure(scrollregion=self.canvas.bbox('all'))

        def configure_canvas_width(event):
            self.canvas.itemconfig(self.canvas_window, width=event.width)

        self.grid_frame.bind('<Configure>', configure_scroll)
        self.canvas.bind('<Configure>', configure_canvas_width)

        # Enable mousewheel scrolling
        def on_mousewheel(event):
            self.canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

        self.canvas.bind_all('<MouseWheel>', on_mousewheel)

        # Build the grid
        self.build_grid()

    def toggle_section(self, section):
        """Toggle visibility of a section."""
        if self.section_visible[section]:
            self.section_frames[section].pack_forget()
            self.section_visible[section] = False
        else:
            # Re-pack in correct order
            for s in range(4):
                if s == section:
                    self.section_frames[s].pack(fill=tk.X, padx=10, pady=5)
                    self.section_visible[s] = True
                elif self.section_visible[s]:
                    self.section_frames[s].pack_forget()
                    self.section_frames[s].pack(fill=tk.X, padx=10, pady=5)

    def build_grid(self):
        """Build the inventory grid with sections stacked vertically."""
        # Row labels: A-F with A at bottom (so display order is F, E, D, C, B, A)
        row_labels = ['F', 'E', 'D', 'C', 'B', 'A']

        # 4 sections of 5 columns each
        num_sections = 4
        cols_per_section = 5

        # Build each section as a separate frame
        for section in range(num_sections):
            section_start_col = section * cols_per_section
            section_end_col = section_start_col + cols_per_section

            # Section container
            section_container = tk.Frame(self.grid_frame, bg='#2b2b2b')
            section_container.pack(fill=tk.X, padx=10, pady=(0, 30))

            # Section header with toggle button
            header_frame = tk.Frame(section_container, bg='#3b3b3b')
            header_frame.pack(fill=tk.X, pady=(0, 10))

            toggle_btn = tk.Button(
                header_frame,
                text=f"[-] Columns {section_start_col + 1}-{section_end_col}",
                font=('Arial', 12, 'bold'),
                bg='#ffcc00',
                fg='#2b2b2b',
                relief=tk.RAISED,
                padx=15,
                pady=5,
                cursor='hand2'
            )
            toggle_btn.pack(side=tk.LEFT, padx=5, pady=5)

            # Content frame (the actual grid)
            content_frame = tk.Frame(section_container, bg='#2b2b2b')
            content_frame.pack(fill=tk.X)

            self.section_frames[section] = content_frame
            self.section_visible[section] = True

            # Configure toggle button command
            def make_toggle(s, btn, cf):
                def toggle():
                    if self.section_visible[s]:
                        cf.pack_forget()
                        self.section_visible[s] = False
                        btn.configure(text=f"[+] Columns {s * 5 + 1}-{s * 5 + 5}")
                    else:
                        cf.pack(fill=tk.X)
                        self.section_visible[s] = True
                        btn.configure(text=f"[-] Columns {s * 5 + 1}-{s * 5 + 5}")
                return toggle

            toggle_btn.configure(command=make_toggle(section, toggle_btn, content_frame))

            # Column weights
            content_frame.grid_columnconfigure(0, weight=0)  # Row label
            for i in range(1, cols_per_section + 1):
                content_frame.grid_columnconfigure(i, weight=1)

            # Column headers
            header_spacer = tk.Label(content_frame, text="", bg='#2b2b2b', width=3)
            header_spacer.grid(row=0, column=0)

            for col_idx in range(cols_per_section):
                actual_col = section_start_col + col_idx
                col_label = tk.Label(
                    content_frame,
                    text=f"{actual_col + 1}",
                    font=('Arial', 12, 'bold'),
                    bg='#3b3b3b',
                    fg='white',
                    relief=tk.RAISED,
                    pady=5
                )
                col_label.grid(row=0, column=col_idx + 1, sticky='ew', padx=2, pady=(0, 5))

            # Grid rows for this section (F at top, A at bottom)
            for display_row, row_letter in enumerate(row_labels):
                data_row = 5 - display_row  # A=0, B=1, C=2, D=3, E=4, F=5
                grid_row = display_row + 1

                # Row label
                row_lbl = tk.Label(
                    content_frame,
                    text=row_letter,
                    font=('Arial', 14, 'bold'),
                    bg='#3b3b3b',
                    fg='white',
                    relief=tk.RAISED,
                    padx=15,
                    pady=8
                )
                row_lbl.grid(row=grid_row, column=0, sticky='nsew', padx=(0, 5), pady=2)

                for col_idx in range(cols_per_section):
                    actual_col = section_start_col + col_idx
                    grid_col = col_idx + 1

                    # Cell frame containing 2 slots side by side
                    cell_frame = tk.Frame(
                        content_frame,
                        bg='#4a4a4a',
                        relief=tk.SUNKEN,
                        bd=2
                    )
                    cell_frame.grid(row=grid_row, column=grid_col, sticky='nsew', padx=2, pady=2)
                    cell_frame.grid_columnconfigure(0, weight=1)
                    cell_frame.grid_columnconfigure(1, weight=1)
                    cell_frame.grid_rowconfigure(0, weight=1)

                    for slot in range(self.slots_per_cell):
                        slot_entry = tk.Entry(
                            cell_frame,
                            font=('Arial', 14),
                            bg='#5a5a5a',
                            fg='white',
                            insertbackground='white',
                            relief=tk.FLAT,
                            justify='center',
                            takefocus=True,
                            state='normal'
                        )
                        slot_entry.grid(row=0, column=slot, sticky='nsew', padx=3, pady=5)

                        # Store reference using data_row for correct data mapping
                        self.slot_entries[(data_row, actual_col, slot)] = slot_entry

                        # Bind click to focus
                        slot_entry.bind('<Button-1>', lambda e, entry=slot_entry: entry.focus_set())

                        # Bind events
                        slot_entry.bind('<FocusOut>',
                            lambda e, r=data_row, c=actual_col, s=slot: self.on_entry_change(r, c, s))
                        slot_entry.bind('<Return>',
                            lambda e, r=data_row, c=actual_col, s=slot: self.on_entry_change(r, c, s))

    def update_entry_color(self, entry, value):
        """Update entry color based on value length."""
        if not value:
            entry.configure(bg='#5a5a5a')  # Empty - gray
        elif len(value) == 7:
            entry.configure(bg='#6a8a6a')  # Valid - green
        else:
            entry.configure(bg='#8a4a4a')  # Invalid length - red

    def on_entry_change(self, row, col, slot):
        """Handle changes to entry fields."""
        entry = self.slot_entries[(row, col, slot)]
        value = entry.get().strip()
        self.inventory[row][col][slot] = value

        # Visual feedback based on length
        self.update_entry_color(entry, value)

    def save_data(self):
        """Save inventory data to JSON file."""
        # Update inventory from all entries
        for (row, col, slot), entry in self.slot_entries.items():
            self.inventory[row][col][slot] = entry.get().strip()

        try:
            with open(self.data_file, 'w') as f:
                json.dump(self.inventory, f, indent=2)
            messagebox.showinfo("Success", f"Data saved to {self.data_file}")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save: {str(e)}")

    def load_data(self):
        """Load inventory data from JSON file."""
        if not os.path.exists(self.data_file):
            return

        try:
            with open(self.data_file, 'r') as f:
                loaded_data = json.load(f)

            # Validate structure
            if (len(loaded_data) == self.rows and
                len(loaded_data[0]) == self.columns and
                len(loaded_data[0][0]) == self.slots_per_cell):

                self.inventory = loaded_data

                # Update UI
                for (row, col, slot), entry in self.slot_entries.items():
                    value = self.inventory[row][col][slot]
                    entry.delete(0, tk.END)
                    entry.insert(0, value)

                    # Visual feedback based on length
                    self.update_entry_color(entry, value)
            else:
                messagebox.showwarning("Warning", "Data file structure mismatch")

        except json.JSONDecodeError:
            messagebox.showerror("Error", "Invalid JSON file")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load: {str(e)}")

    def clear_all(self):
        """Clear all inventory data."""
        if messagebox.askyesno("Confirm", "Clear all inventory data?"):
            self.inventory = self.create_empty_inventory()

            for entry in self.slot_entries.values():
                entry.delete(0, tk.END)
                entry.configure(bg='#5a5a5a')


def main():
    root = tk.Tk()
    root.state('zoomed')  # Fullscreen on Windows
    root.configure(bg='#2b2b2b')

    app = InventoryTracker(root)

    # Force focus to the window after it's displayed
    root.after(100, lambda: root.focus_force())

    root.mainloop()


if __name__ == "__main__":
    main()
