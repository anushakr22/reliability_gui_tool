import tkinter as tk
from tkinter import filedialog, messagebox
from tkinter import ttk
import pandas as pd

from analysis import reliability_analysis


file_path = None
df = None
test_rows = []
results_store = {}


def load_file():
    global df, file_path

    path = filedialog.askopenfilename()

    if not path:
        return

    if not path.endswith(".xlsx"):
        messagebox.showwarning(
            "Invalid File",
            "Please upload an XLSX file only."
        )
        return

    df = pd.read_excel(path)
    file_path = path

    filename = path.split("/")[-1]

    file_label.config(
        text=f"File uploaded successfully: {filename}",
        fg="green"
    )

    columns = list(df.columns)

    for row in test_rows:
        row["ch1"]["values"] = columns
        row["ch2"]["values"] = columns
        row["ch1"].set("")
        row["ch2"].set("")
        row["test"].set("")

    ids_entry.delete(0, tk.END)
    result_box.delete("1.0", tk.END)
    results_store.clear()


def add_test_row():

    if len(test_rows) >= 4:
        messagebox.showwarning(
            "Limit reached",
            "Maximum 4 tests allowed."
        )
        return

    row_frame = tk.Frame(test_frame)
    row_frame.pack(pady=3)

    test_dropdown = ttk.Combobox(
        row_frame,
        values=["LL_P1", "LL_P2", "LL_DTT", "SR"],
        width=10
    )
    test_dropdown.pack(side=tk.LEFT, padx=5)

    ch1_dropdown = ttk.Combobox(row_frame, width=20)
    ch1_dropdown.pack(side=tk.LEFT, padx=5)

    ch2_dropdown = ttk.Combobox(row_frame, width=20)
    ch2_dropdown.pack(side=tk.LEFT, padx=5)

    if df is not None:
        cols = list(df.columns)
        ch1_dropdown["values"] = cols
        ch2_dropdown["values"] = cols

    test_rows.append({
        "test": test_dropdown,
        "ch1": ch1_dropdown,
        "ch2": ch2_dropdown
    })


def run_analysis():

    if df is None:
        messagebox.showwarning("No file", "Please upload a file first.")
        return

    ids = ids_entry.get()
    ids = [int(x) for x in ids.split(",")] if ids else None

    result_box.delete("1.0", tk.END)
    results_store.clear()

    for row in test_rows:

        test_type = row["test"].get()
        ch1 = row["ch1"].get()
        ch2 = row["ch2"].get()

        if not test_type or not ch1 or not ch2:
            messagebox.showwarning(
                "Missing inputs",
                "Please complete all test rows."
            )
            return

        results = reliability_analysis(df, ch1, ch2, test_type, ids)

        results_store[test_type] = results

        table_text = results["table"].to_string()

        output = f"""
================ {test_type} ================

Percent Agreement: {results['agreement']} %

Cohen's Kappa: {results['kappa']}

Interpretation: {results['interpretation']}

Contingency Table
{table_text}

95% Confidence Interval
{results['ci']}

"""

        result_box.insert(tk.END, output)


def export_results():

    if not results_store:
        messagebox.showwarning(
            "No results",
            "Run analysis before exporting."
        )
        return

    save_path = filedialog.asksaveasfilename(
        defaultextension=".xlsx",
        filetypes=[("Excel file","*.xlsx")]
    )

    if not save_path:
        return

    writer = pd.ExcelWriter(save_path, engine="openpyxl")

    summary_rows = []

    for test, res in results_store.items():

        summary_rows.append({
            "Test": test,
            "Agreement %": res["agreement"],
            "Kappa": res["kappa"],
            "Interpretation": res["interpretation"]
        })

        res["table"].to_excel(writer, sheet_name=f"{test}_table")

    summary_df = pd.DataFrame(summary_rows)

    summary_df.to_excel(writer, sheet_name="Summary", index=False)

    writer.close()

    messagebox.showinfo("Success", "Results exported successfully.")


root = tk.Tk()
root.title("Chiropractor Reliability Tool")
root.geometry("750x650")


title = tk.Label(
    root,
    text="Chiropractor Reliability Analysis Tool",
    font=("Arial",14,"bold")
)
title.pack(pady=10)


tk.Button(root, text="Upload Excel File", command=load_file).pack()

file_label = tk.Label(root, text="No file uploaded", fg="gray")
file_label.pack(pady=5)


test_frame = tk.Frame(root)
test_frame.pack(pady=10)


header = tk.Frame(test_frame)
header.pack()

tk.Label(header, text="Test", width=12).pack(side=tk.LEFT)
tk.Label(header, text="Chairo1 Column", width=25).pack(side=tk.LEFT)
tk.Label(header, text="Chairo2 Column", width=25).pack(side=tk.LEFT)


add_test_row()


tk.Button(
    root,
    text="Add Test",
    command=add_test_row
).pack(pady=5)


tk.Label(root, text="IDs to remove (optional)").pack()
ids_entry = tk.Entry(root)
ids_entry.pack()


tk.Button(
    root,
    text="Run Analysis",
    command=run_analysis
).pack(pady=10)


tk.Button(
    root,
    text="Export Results to Excel",
    command=export_results
).pack()


result_box = tk.Text(root, height=22, width=90)
result_box.pack(pady=10)


root.mainloop()