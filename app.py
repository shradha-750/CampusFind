"""CampusFind desktop application. Run this file in IDLE (F5)."""
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import date
import csv
from models import CATEGORIES, LOCATIONS
from storage import LostFoundSystem
from matching import classify_match
from analytics import generate_statistics, comparison_results

NAVY = '#173451'
BLUE = '#27638b'
BG = '#f1f5f9'
INK = '#20354a'


class CampusFind(tk.Tk):
    def __init__(self, system):
        super().__init__()
        self.system = system
        self.title('CampusFind | Campus Lost and Found')
        self.geometry('1120x740')
        self.minsize(900, 620)
        self.configure(bg=BG)
        style = ttk.Style(self)
        style.theme_use('clam')
        style.configure('TButton', padding=7, font=('Arial', 10))
        style.configure('Treeview', rowheight=27, font=('Arial', 10))
        style.configure('Treeview.Heading', font=('Arial', 10, 'bold'), background='#dce7f0', foreground=INK)
        style.configure('TLabel', background=BG, foreground=INK, font=('Arial', 11))
        style.configure('TFrame', background=BG)
        sidebar = tk.Frame(self, bg=NAVY, width=205)
        sidebar.pack(side='left', fill='y')
        sidebar.pack_propagate(False)
        tk.Label(sidebar, text='CampusFind', bg=NAVY, fg='white', font=('Arial', 22, 'bold')).pack(pady=(28, 4))
        tk.Label(sidebar, text='REPORT  /  MATCH  /  RECOVER', bg=NAVY, fg='#b9d4e5', font=('Arial', 8)).pack(pady=(0, 28))
        for label, action in [('Dashboard', self.dashboard), ('Report lost item', lambda: self.report('Lost')),
                              ('Report found item', lambda: self.report('Found')), ('Search / all records', self.search),
                              ('Smart matching', self.matches), ('Analytics', self.analytics), ('Exit', self.destroy)]:
            tk.Button(sidebar, text=label, anchor='w', padx=18, pady=12, relief='flat', bg=NAVY, fg='white',
                      activebackground=BLUE, activeforeground='white', font=('Arial', 11), command=action).pack(fill='x')
        tk.Label(sidebar, text='GROUP 21 | PYTHON PROJECT', bg=NAVY, fg='#b9d4e5', font=('Arial', 8)).pack(side='bottom', pady=20)
        self.body = tk.Frame(self, bg=BG, padx=22, pady=18)
        self.body.pack(side='left', fill='both', expand=True)
        self.dashboard()

    def page(self, title, subtitle):
        for child in self.body.winfo_children():
            child.destroy()
        tk.Label(self.body, text=title, fg=NAVY, bg=BG, font=('Arial', 23, 'bold')).pack(anchor='w')
        tk.Label(self.body, text=subtitle, fg='#52697e', bg=BG, font=('Arial', 10), wraplength=700, justify='left').pack(anchor='w', pady=(3, 17))

    def table(self, parent, columns, widths, rows, height=10):
        frame = ttk.Frame(parent)
        frame.pack(fill='both', expand=True, pady=5)
        tree = ttk.Treeview(frame, columns=columns, show='headings', height=height, selectmode='browse')
        for col, width in zip(columns, widths):
            tree.heading(col, text=col)
            tree.column(col, width=width, minwidth=55, stretch=True)
        ybar = ttk.Scrollbar(frame, orient='vertical', command=tree.yview)
        xbar = ttk.Scrollbar(frame, orient='horizontal', command=tree.xview)
        tree.configure(yscrollcommand=ybar.set, xscrollcommand=xbar.set)
        tree.grid(row=0, column=0, sticky='nsew')
        ybar.grid(row=0, column=1, sticky='ns')
        xbar.grid(row=1, column=0, sticky='ew')
        frame.rowconfigure(0, weight=1)
        frame.columnconfigure(0, weight=1)
        for i, row in enumerate(rows):
            tree.insert('', 'end', values=row, tags=('odd' if i % 2 else 'even',))
        tree.tag_configure('odd', background='#edf4fa')
        tree.tag_configure('even', background='white')
        return tree

    @staticmethod
    def record_rows(records):
        return [(r.item_id, r.name, r.report_type(), r.category, r.colour, r.location, r.date, r.status) for r in records]

    def record_table(self, parent, records):
        return self.table(parent, ('ID', 'Item', 'Type', 'Category', 'Colour', 'Location', 'Date', 'Status'),
                          (62, 155, 65, 100, 75, 110, 100, 90), self.record_rows(records))

    def details(self, item):
        messagebox.showinfo('Item details', '\n'.join(f'{k}: {v or "-"}' for k, v in item.to_dict().items()), parent=self)

    def dashboard(self):
        self.page('Welcome to CampusFind', 'A local prototype for campus lost-and-found reporting, matching and recovery.')
        s = generate_statistics(self.system.records)
        tiles = ttk.Frame(self.body)
        tiles.pack(fill='x')
        for i, (name, value) in enumerate([('Total reports', s['total']), ('Active lost', s['active_lost']), ('Active found', s['active_found']),
                                           ('Items returned', s['recovered']), ('Recovery rate', f"{s['rate']:.1f}%")]):
            tile = tk.Frame(tiles, bg='white', padx=10, pady=12, highlightbackground='#d9e4ee', highlightthickness=1)
            tile.grid(row=i//3, column=i%3, sticky='nsew', padx=4, pady=4)
            tiles.columnconfigure(i%3, weight=1)
            tk.Label(tile, text=name, bg='white', fg='#52697e', font=('Arial', 10)).pack(anchor='w')
            tk.Label(tile, text=value, bg='white', fg=BLUE, font=('Arial', 24, 'bold')).pack(anchor='w')
        ttk.Label(self.body, text='Recently added records', font=('Arial', 14, 'bold')).pack(anchor='w', pady=(18, 4))
        tree = self.record_table(self.body, list(reversed(self.system.records))[:8])
        tree.bind('<Double-1>', lambda e: self.show_selected(tree))
        ttk.Button(self.body, text='View all records', command=self.search).pack(anchor='e', pady=5)

    def show_selected(self, tree):
        if tree.selection():
            self.details(self.system.get(tree.item(tree.selection()[0], 'values')[0]))

    def report(self, kind):
        self.page(f'Report {kind.lower()} item', 'Enter the details below. A unique ID is assigned automatically on saving.')
        form = ttk.Frame(self.body)
        form.pack(fill='x', pady=8)
        form.columnconfigure(1, weight=1)
        fields = {}
        for i, (key, label, choices, default) in enumerate([
                ('name', 'Item name *', None, ''), ('category', 'Category *', CATEGORIES, CATEGORIES[0]),
                ('colour', 'Colour *', None, ''), ('location', 'Campus location *', LOCATIONS, LOCATIONS[0]),
                ('date_text', 'Date (YYYY-MM-DD) *', None, date.today().isoformat())]):
            ttk.Label(form, text=label).grid(row=i, column=0, sticky='w', padx=(0, 20), pady=8)
            var = tk.StringVar(value=default)
            fields[key] = var
            widget = ttk.Combobox(form, textvariable=var, values=choices, state='readonly') if choices else ttk.Entry(form, textvariable=var)
            widget.grid(row=i, column=1, sticky='ew', pady=8)
        ttk.Label(form, text='Description (optional)').grid(row=5, column=0, sticky='nw', pady=8)
        description = tk.Text(form, height=4, font=('Arial', 11), wrap='word')
        description.grid(row=5, column=1, sticky='ew', pady=8)
        ttk.Label(self.body, text='Do not enter phone numbers, ID numbers or other private information.').pack(anchor='w', pady=8)
        def submit():
            try:
                item = self.system.add_item(kind, **{k: v.get().strip() for k, v in fields.items()}, description=description.get('1.0', 'end').strip())
            except (ValueError, OSError) as exc:
                messagebox.showerror('Unable to save', str(exc), parent=self)
                return
            messagebox.showinfo('Report saved', f'{item.item_id}: {item.name} saved successfully.', parent=self)
            self.dashboard()
        ttk.Button(self.body, text='Save report', command=submit).pack(anchor='e', pady=8)

    def search(self):
        self.page('Search and all records', 'Filter reports or double-click a row to inspect its details.')
        form = ttk.Frame(self.body)
        form.pack(fill='x')
        inputs = {}
        for i, (key, label, choices) in enumerate([('keyword', 'Keyword / ID', None), ('kind', 'Report type', ('All','Lost','Found')),
                ('status', 'Status', ('All','Active','Recovered')), ('category','Category', ('All',)+CATEGORIES),
                ('location','Location', ('All',)+LOCATIONS), ('colour','Colour', None), ('date_text','Date (YYYY-MM-DD)',None)]):
            row, col = divmod(i, 4)
            cell = ttk.Frame(form)
            cell.grid(row=row, column=col, sticky='ew', padx=3, pady=3)
            form.columnconfigure(col, weight=1)
            ttk.Label(cell, text=label).pack(anchor='w')
            v = tk.StringVar(value='All' if choices else '')
            inputs[key] = v
            widget = ttk.Combobox(cell, textvariable=v, values=choices, state='readonly', width=15) if choices else ttk.Entry(cell, textvariable=v, width=15)
            widget.pack(fill='x')
        count = ttk.Label(self.body, text='')
        controls = ttk.Frame(self.body)
        controls.pack(fill='x', pady=6)
        count.pack(anchor='w')
        results = ttk.Frame(self.body)
        results.pack(fill='both', expand=True)
        def refresh():
            for c in results.winfo_children():
                c.destroy()
            records = self.system.search_items(**{k: v.get().strip() for k,v in inputs.items()})
            count.configure(text=f'{len(records)} record(s) found')
            tree = self.record_table(results, records)
            tree.bind('<Double-1>', lambda e: self.show_selected(tree))
        def reset():
            for k, v in inputs.items():
                v.set('All' if k in ('kind','status','category','location') else '')
            refresh()
        ttk.Button(controls, text='Search', command=refresh).pack(side='left', padx=3)
        ttk.Button(controls, text='Reset filters', command=reset).pack(side='left', padx=3)
        refresh()

    def matches(self):
        self.page('Smart matching', 'Select an active lost report. Review ranked found items before confirming ownership.')
        lost = [r for r in self.system.records if r.report_type() == 'Lost' and r.status == 'Active']
        if not lost:
            ttk.Label(self.body, text='No active lost items. Report one first.').pack(anchor='w')
            return
        choices = {f'{r.item_id} | {r.name}':r.item_id for r in lost}
        selected = tk.StringVar(value=next(iter(choices)))
        picker = ttk.Combobox(self.body, textvariable=selected, values=list(choices), state='readonly')
        picker.pack(fill='x', pady=5)
        results = ttk.Frame(self.body)
        results.pack(fill='both', expand=True)
        def refresh():
            for c in results.winfo_children():
                c.destroy()
            lost_id = choices[selected.get()]
            candidates = self.system.find_matches(lost_id)
            ttk.Label(results, text=f'{len(candidates)} recommended match(es) for {lost_id}').pack(anchor='w')
            rows = [(f.item_id, f.name, score, classify_match(score), '/'.join(str(points[k]) for k in ('Name','Category','Colour','Location','Date'))) for f,score,points in candidates]
            tree = self.table(results, ('Found ID','Item','Score','Classification','Points N/C/K/L/D'), (80,160,65,170,155), rows)
            tree.bind('<Double-1>', lambda e: self.show_selected(tree))
            ttk.Label(results, text='Points: name / category / colour / location / date. Score is not proof of ownership.').pack(anchor='w', pady=5)
            def recover():
                if not tree.selection():
                    messagebox.showwarning('Select a match', 'Select a found item first.', parent=self)
                    return
                found_id = tree.item(tree.selection()[0], 'values')[0]
                if not messagebox.askyesno('Verify ownership', f'Have you manually verified ownership and physically returned the item?\n\nClose {lost_id} and {found_id}?', parent=self):
                    return
                try:
                    self.system.mark_recovered(lost_id, found_id, verified=True)
                except (ValueError, OSError) as exc:
                    messagebox.showerror('Recovery failed', str(exc), parent=self)
                    return
                messagebox.showinfo('Recovery recorded', 'Both linked records are now recovered.', parent=self)
                self.matches()
            ttk.Button(results, text='Confirm verified recovery', command=recover).pack(anchor='e', pady=6)
        ttk.Button(self.body, text='Find matches', command=refresh).pack(anchor='e', pady=5)
        picker.bind('<<ComboboxSelected>>', lambda event: refresh())
        refresh()

    def analytics(self):
        self.page('Data analytics', 'Counts reflect the records currently loaded. Sample data is simulated, not campus survey data.')
        s = generate_statistics(self.system.records)
        ttk.Label(self.body, text=f"Reports: {s['total']}   |   Lost: {s['lost']}   |   Found: {s['found']}   |   Returned: {s['recovered']}   |   Recovery rate: {s['rate']:.1f}%", font=('Arial', 11, 'bold')).pack(anchor='w')
        canvas = tk.Canvas(self.body, bg='white', height=340, highlightthickness=0)
        canvas.pack(fill='both', expand=True, pady=10)
        def draw(event=None):
            canvas.delete('all')
            width = max(canvas.winfo_width(), 500)
            def bars(title, data, x, available):
                canvas.create_text(x+10, 18, text=title, fill=NAVY, font=('Arial', 12, 'bold'), anchor='w')
                if not data:
                    canvas.create_text(x+10, 50, text='No lost reports yet', anchor='w', fill=INK)
                maximum = max(data.values(), default=1)
                for i,(label, count) in enumerate(data.most_common()):
                    y = 43+i*36
                    canvas.create_text(x+10, y, text=label, anchor='w', fill=INK, font=('Arial', 9))
                    bar = max(30, available-155)*count/maximum
                    canvas.create_rectangle(x+110, y-8, x+110+bar, y+8, fill=BLUE, outline='')
                    canvas.create_text(x+116+bar, y, text=str(count), anchor='w', fill=INK)
            bars('Lost reports by category', s['categories'], 0, width/2)
            bars('Lost reports by location', s['locations'], width/2, width/2)
        canvas.bind('<Configure>', draw)
        ttk.Label(self.body, text='Recovery rate = recovered lost reports / all lost reports x 100.').pack(anchor='w')
        buttons = ttk.Frame(self.body)
        buttons.pack(fill='x', pady=6)
        ttk.Button(buttons, text='Matching performance comparison', command=self.comparison).pack(side='left', padx=3)
        ttk.Button(buttons, text='Export records CSV', command=self.export).pack(side='left', padx=3)

    def comparison(self):
        self.page('Matching performance', 'Controlled simulated examples with known pair labels; not a real-world accuracy estimate.')
        rows = comparison_results()
        def metrics(index):
            return tuple(sum(row[1] == truth and row[index] == predicted for row in rows) for truth,predicted in ((True,True),(False,True),(True,False),(False,False)))
        a,b = metrics(2), metrics(3)
        ttk.Label(self.body, text=f'Exact: TP {a[0]}, FP {a[1]}, FN {a[2]}, TN {a[3]} | Weighted: TP {b[0]}, FP {b[1]}, FN {b[2]}, TN {b[3]}').pack(anchor='w')
        self.table(self.body, ('Scenario','True pair?','Exact','Weighted','Score'), (260,95,80,90,80),
                   [(n,'Yes' if t else 'No','Yes' if e else 'No','Yes' if w else 'No',s if s is not None else 'Skipped') for n,t,e,w,s in rows])
        ttk.Label(self.body, text='Weighted matching finds more true pairs here, but also suggests a false match. Manual verification remains necessary.', wraplength=650).pack(anchor='w', pady=8)
        ttk.Button(self.body, text='Back to analytics', command=self.analytics).pack(anchor='e')

    def export(self):
        path = filedialog.asksaveasfilename(parent=self, defaultextension='.csv', filetypes=[('CSV files','*.csv')])
        if not path:
            return
        try:
            with open(path,'w',newline='',encoding='utf-8') as f:
                fields = ['item_id','name','category','colour','location','date_text','description','status','linked_id','report_type']
                writer = csv.DictWriter(f, fieldnames=fields)
                writer.writeheader()
                for r in self.system.records:
                    # Protect spreadsheet users from formula injection in user-entered text.
                    writer.writerow({k: "'"+v if isinstance(v,str) and v.lstrip().startswith(('=','+','-','@')) else v for k,v in r.to_dict().items()})
            messagebox.showinfo('Exported', 'CSV export saved.', parent=self)
        except OSError as exc:
            messagebox.showerror('Export failed', str(exc), parent=self)


def main():
    try:
        system = LostFoundSystem()
    except (OSError, ValueError, TypeError, KeyError) as exc:
        root = tk.Tk()
        root.withdraw()
        messagebox.showerror('Could not load records', f'{exc}\nYour existing file has not been overwritten. Restore or rename records.json.')
        root.destroy()
        return
    CampusFind(system).mainloop()


if __name__ == '__main__':
    main()
