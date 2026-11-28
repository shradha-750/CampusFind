"""Run this file in IDLE (F5) to open CampusFind."""
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import date
import csv
from models import CATEGORIES, LOCATIONS
from storage import LostFoundSystem
from matching import classify_match
from analytics import generate_statistics, comparison_results, comparison_counts

NAVY = '#173451'
BLUE = '#27638b'
BG = '#f1f5f9'


class CampusFind(tk.Tk):
    def __init__(self, system):
        super().__init__()
        self.system = system
        self.title('CampusFind | Campus Lost and Found')
        self.geometry('1120x740')
        self.minsize(940, 620)
        self.configure(bg=BG)
        style = ttk.Style(self)
        style.theme_use('clam')
        style.configure('TFrame', background=BG)
        style.configure('TLabel', background=BG, foreground=NAVY, font=('Arial', 10))
        style.configure('TButton', padding=7)
        style.configure('Treeview', rowheight=26, font=('Arial', 10))
        style.configure('Treeview.Heading', background='#dce7f0', font=('Arial', 10, 'bold'))

        sidebar = tk.Frame(self, bg=NAVY, width=200)
        sidebar.pack(side='left', fill='y')
        sidebar.pack_propagate(False)
        tk.Label(sidebar, text='CampusFind', bg=NAVY, fg='white',
                 font=('Arial', 22, 'bold')).pack(pady=(26, 5))
        tk.Label(sidebar, text='REPORT / MATCH / RECOVER', bg=NAVY,
                 fg='#b9d4e5', font=('Arial', 8)).pack(pady=(0, 20))
        buttons = [('Dashboard', self.dashboard), ('Report lost item', self.report_lost),
                   ('Report found item', self.report_found), ('Search / all records', self.search),
                   ('Smart matching', self.matches), ('Analytics', self.analytics), ('Exit', self.destroy)]
        for label, action in buttons:
            tk.Button(sidebar, text=label, command=action, bg=NAVY, fg='white',
                      activebackground=BLUE, activeforeground='white', anchor='w',
                      relief='flat', padx=18, pady=11, font=('Arial', 11)).pack(fill='x')
        tk.Label(sidebar, text='GROUP 21 | PYTHON PROJECT', bg=NAVY,
                 fg='#b9d4e5', font=('Arial', 8)).pack(side='bottom', pady=20)
        self.body = ttk.Frame(self, padding=22)
        self.body.pack(fill='both', expand=True)
        self.dashboard()

    # Clear the old page and display the new heading.
    def page(self, title, subtitle):
        for widget in self.body.winfo_children():
            widget.destroy()
        ttk.Label(self.body, text=title, font=('Arial', 23, 'bold')).pack(anchor='w')
        ttk.Label(self.body, text=subtitle, wraplength=680).pack(anchor='w', pady=(5, 17))

    def table(self, parent, columns, rows):
        frame = ttk.Frame(parent)
        frame.pack(fill='both', expand=True, pady=5)
        tree = ttk.Treeview(frame, columns=columns, show='headings', selectmode='browse')
        for column in columns:
            tree.heading(column, text=column)
            tree.column(column, width=100, minwidth=60)
        ybar = ttk.Scrollbar(frame, orient='vertical', command=tree.yview)
        xbar = ttk.Scrollbar(frame, orient='horizontal', command=tree.xview)
        tree.configure(yscrollcommand=ybar.set, xscrollcommand=xbar.set)
        tree.grid(row=0, column=0, sticky='nsew')
        ybar.grid(row=0, column=1, sticky='ns')
        xbar.grid(row=1, column=0, sticky='ew')
        frame.rowconfigure(0, weight=1)
        frame.columnconfigure(0, weight=1)
        tree.tag_configure('even', background='#edf4fa')
        for i, row in enumerate(rows):
            tag = 'even' if i % 2 == 0 else 'odd'
            tree.insert('', 'end', values=row, tags=(tag,))
        return tree

    def record_table(self, parent, records):
        rows = []
        for r in records:
            rows.append((r.item_id, r.name, r.report_type(), r.category,
                         r.colour, r.location, r.date, r.status))
        tree = self.table(parent, ('ID', 'Item', 'Type', 'Category', 'Colour',
                                   'Location', 'Date', 'Status'), rows)
        tree.column('Item', width=155)
        tree.bind('<Double-1>', lambda event: self.details(tree))
        return tree

    def details(self, tree):
        if not tree.selection():
            return
        item_id = tree.item(tree.selection()[0], 'values')[0]
        item = self.system.get(item_id)
        text = ''
        for key, value in item.to_dict().items():
            text += f'{key}: {value or "-"}\n'
        messagebox.showinfo('Item details', text, parent=self)

    def dashboard(self):
        self.page('Welcome to CampusFind', 'A local prototype for campus lost and found.')
        s = generate_statistics(self.system.records)
        tiles = ttk.Frame(self.body)
        tiles.pack(fill='x')
        values = [('Total reports', s['total']), ('Active lost', s['active_lost']),
                  ('Active found', s['active_found']), ('Items returned', s['recovered']),
                  ('Recovery rate', f"{s['rate']:.1f}%")]
        for i, (name, value) in enumerate(values):
            tile = tk.Frame(tiles, bg='white', padx=12, pady=12)
            tile.grid(row=i // 3, column=i % 3, padx=4, pady=4, sticky='nsew')
            tiles.columnconfigure(i % 3, weight=1)
            tk.Label(tile, text=name, bg='white', fg=NAVY).pack(anchor='w')
            tk.Label(tile, text=value, bg='white', fg=BLUE,
                     font=('Arial', 24, 'bold')).pack(anchor='w')
        ttk.Label(self.body, text='Recently added records', font=('Arial', 14, 'bold')).pack(anchor='w', pady=(16, 2))
        self.record_table(self.body, self.system.records[::-1][:8])
        ttk.Button(self.body, text='View all records', command=self.search).pack(anchor='e')

    # Reusable input field; a list of choices creates a dropdown.
    def field(self, parent, label, row, choices=None, default=''):
        ttk.Label(parent, text=label).grid(row=row, column=0, sticky='w', padx=(0, 20), pady=5)
        if choices:
            widget = ttk.Combobox(parent, values=choices, state='readonly')
            widget.set(default)
        else:
            widget = ttk.Entry(parent)
            widget.insert(0, default)
        widget.grid(row=row, column=1, sticky='ew', pady=5)
        return widget

    def report_lost(self):
        self.report('Lost')

    def report_found(self):
        self.report('Found')

    def report(self, kind):
        self.page('Report ' + kind.lower() + ' item', 'A unique item ID will be assigned automatically.')
        form = ttk.Frame(self.body)
        form.pack(fill='x')
        form.columnconfigure(1, weight=1)
        name = self.field(form, 'Item name *', 0)
        category = self.field(form, 'Category *', 1, CATEGORIES, CATEGORIES[0])
        colour = self.field(form, 'Colour *', 2)
        location = self.field(form, 'Campus location *', 3, LOCATIONS, LOCATIONS[0])
        dt = self.field(form, 'Date (YYYY-MM-DD) *', 4, default=date.today().isoformat())
        desc = self.field(form, 'Description (optional)', 5)
        ttk.Label(self.body, text='Do not enter phone numbers, ID numbers or other private information.').pack(anchor='w', pady=10)

        def save():
            try:
                item = self.system.add_item(kind, name.get(), category.get(), colour.get(),
                                            location.get(), dt.get().strip(), desc.get())
            except (ValueError, OSError) as error:
                messagebox.showerror('Unable to save', str(error), parent=self)
                return
            messagebox.showinfo('Report saved', item.item_id + ' saved successfully.', parent=self)
            self.dashboard()
        ttk.Button(self.body, text='Save report', command=save).pack(anchor='e', pady=8)

    def search(self):
        self.page('Search and all records', 'Use the filters or double-click a record to view details.')
        form = ttk.Frame(self.body)
        form.pack(fill='x')
        form.columnconfigure(1, weight=1)
        keyword = self.field(form, 'Keyword / ID', 0)
        kind = self.field(form, 'Report type', 1, ('All', 'Lost', 'Found'), 'All')
        status = self.field(form, 'Status', 2, ('All', 'Active', 'Recovered'), 'All')
        category = self.field(form, 'Category', 3, ('All',) + CATEGORIES, 'All')
        location = self.field(form, 'Location', 4, ('All',) + LOCATIONS, 'All')
        colour = self.field(form, 'Colour', 5)
        dt = self.field(form, 'Date', 6)
        controls = ttk.Frame(self.body)
        controls.pack(fill='x')
        count = ttk.Label(self.body)
        count.pack(anchor='w')
        results = ttk.Frame(self.body)
        results.pack(fill='both', expand=True)

        def refresh():
            for widget in results.winfo_children():
                widget.destroy()
            records = self.system.search_items(keyword.get(), kind.get(), status.get(),
                       category.get(), location.get(), colour.get(), dt.get().strip())
            count.configure(text=f'{len(records)} record(s) found')
            self.record_table(results, records)
        ttk.Button(controls, text='Search', command=refresh).pack(side='left', padx=3)
        ttk.Button(controls, text='Reset filters', command=self.search).pack(side='left', padx=3)
        refresh()

    def matches(self):
        self.page('Smart matching', 'Select an active lost report to compare with found items.')
        choices = []
        for item in self.system.records:
            if item.report_type() == 'Lost' and item.status == 'Active':
                choices.append(item.item_id + ' | ' + item.name)
        if not choices:
            ttk.Label(self.body, text='No active lost items.').pack(anchor='w')
            return
        picker = ttk.Combobox(self.body, values=choices, state='readonly')
        picker.current(0)
        picker.pack(fill='x')
        controls = ttk.Frame(self.body)
        controls.pack(fill='x')
        results = ttk.Frame(self.body)
        results.pack(fill='both', expand=True)

        def refresh(event=None):
            for widget in results.winfo_children():
                widget.destroy()
            lost_id = picker.get().split(' | ')[0]
            candidates = self.system.find_matches(lost_id)
            ttk.Label(results, text=f'{len(candidates)} recommended match(es)').pack(anchor='w')
            rows = []
            for item, score, points in candidates:
                breakdown = list(points.values())
                rows.append((item.item_id, item.name, score, classify_match(score), str(breakdown)))
            tree = self.table(results, ('Found ID', 'Item', 'Score', 'Classification', 'Points'), rows)
            tree.column('Classification', width=175)
            tree.bind('<Double-1>', lambda event: self.details(tree))
            ttk.Label(results, text='Points: Name / Category / Colour / Location / Date. Score is not proof of ownership.').pack(anchor='w')

            def recover():
                if not tree.selection():
                    messagebox.showwarning('Select a match', 'Select a found item first.', parent=self)
                    return
                found_id = tree.item(tree.selection()[0], 'values')[0]
                if not messagebox.askyesno('Verify ownership', 'Have you verified ownership and physically returned the item?', parent=self):
                    return
                try:
                    self.system.mark_recovered(lost_id, found_id, True)
                except (ValueError, OSError) as error:
                    messagebox.showerror('Recovery failed', str(error), parent=self)
                    return
                messagebox.showinfo('Recovery recorded', 'Both linked reports are recovered.', parent=self)
                self.matches()
            ttk.Button(results, text='Confirm verified recovery', command=recover).pack(anchor='e')
        ttk.Button(controls, text='Find matches', command=refresh).pack(anchor='e')
        picker.bind('<<ComboboxSelected>>', refresh)
        refresh()

    def analytics(self):
        self.page('Data analytics', 'Sample data is simulated, not actual campus survey data.')
        s = generate_statistics(self.system.records)
        ttk.Label(self.body, text=f"Reports: {s['total']}   |   Lost: {s['lost']}   |   Found: {s['found']}   |   Returned: {s['recovered']}   |   Recovery: {s['rate']:.1f}%", font=('Arial', 11, 'bold')).pack(anchor='w')
        # Progress bars provide a simple horizontal chart without extra libraries.
        charts = ttk.Frame(self.body)
        charts.pack(fill='both', expand=True, pady=12)
        for title, counts in [('Lost reports by category', s['categories']),
                              ('Lost reports by location', s['locations'])]:
            panel = ttk.Frame(charts, padding=8)
            panel.pack(side='left', fill='both', expand=True)
            ttk.Label(panel, text=title, font=('Arial', 13, 'bold')).pack(anchor='w', pady=8)
            maximum = max(counts.values(), default=1)
            for label, count in counts.most_common():
                ttk.Label(panel, text=f'{label}: {count}').pack(anchor='w')
                ttk.Progressbar(panel, maximum=maximum, value=count).pack(fill='x', pady=(2, 8))
            if not counts:
                ttk.Label(panel, text='No lost reports yet').pack(anchor='w')
        ttk.Label(self.body, text='Recovery rate = recovered lost reports / total lost reports x 100').pack(anchor='w')
        ttk.Button(self.body, text='Matching performance comparison', command=self.comparison).pack(anchor='w', pady=4)
        ttk.Button(self.body, text='Export records CSV', command=self.export).pack(anchor='w', pady=4)

    def comparison(self):
        self.page('Matching performance', 'Seven controlled simulated examples, not real-world accuracy.')
        rows = comparison_results()
        a = comparison_counts(rows, 2)
        b = comparison_counts(rows, 3)
        ttk.Label(self.body, text=f'Exact: TP {a[0]}, FP {a[1]}, FN {a[2]}, TN {a[3]} | Weighted: TP {b[0]}, FP {b[1]}, FN {b[2]}, TN {b[3]}').pack(anchor='w')
        display = []
        for label, truth, exact, weighted, score in rows:
            display.append((label, truth, exact, weighted, score if score is not None else 'Skipped'))
        tree = self.table(self.body, ('Scenario', 'True pair?', 'Exact', 'Weighted', 'Score'), display)
        tree.column('Scenario', width=250)
        ttk.Label(self.body, text='Weighted matching finds more true pairs here, but manual verification is still required.', wraplength=680).pack(anchor='w')
        ttk.Button(self.body, text='Back to analytics', command=self.analytics).pack(anchor='e')

    def export(self):
        path = filedialog.asksaveasfilename(parent=self, defaultextension='.csv', filetypes=[('CSV files', '*.csv')])
        if not path:
            return
        fields = ['item_id', 'name', 'category', 'colour', 'location', 'date_text',
                  'description', 'status', 'linked_id', 'report_type']
        try:
            with open(path, 'w', newline='', encoding='utf-8') as file:
                writer = csv.DictWriter(file, fieldnames=fields)
                writer.writeheader()
                for item in self.system.records:
                    row = item.to_dict()
                    for key, value in row.items():
                        # Keep user text from becoming a spreadsheet formula.
                        if isinstance(value, str) and value.lstrip().startswith(('=', '+', '-', '@')):
                            row[key] = "'" + value
                    writer.writerow(row)
            messagebox.showinfo('Exported', 'CSV export saved.', parent=self)
        except OSError as error:
            messagebox.showerror('Export failed', str(error), parent=self)


def main():
    try:
        system = LostFoundSystem()
    except (OSError, ValueError, TypeError, KeyError, AttributeError) as error:
        root = tk.Tk()
        root.withdraw()
        messagebox.showerror('Could not load records', str(error) + '\nExisting data has not been overwritten.')
        root.destroy()
        return
    CampusFind(system).mainloop()


if __name__ == '__main__':
    main()
