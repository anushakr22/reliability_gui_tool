import tkinter as tk
from tkinter import filedialog, messagebox
from tkinter import ttk
import pandas as pd

from analysis import reliability_analysis

file_path = None
df = None


def load_file():
    global file_path, df

    path = filedialog.askopenfilename()

    if not path:
        return

    if not path.endswith(".xlsx"):
        messagebox.showwarning(
            "Invalid File",
            "Please upload an XLSX file only."
        )
        return

    try:
        df = pd.read_excel(path)
        file_path = path

        filename = path.split("/")[-1]

        file_label.config(
            text=f"File uploaded successfully: {filename}",
            fg="green"
        )

        columns = list(df.columns)

        chairo1_dropdown["values"] = columns
        chairo2_dropdown["values"] = columns

        # clear old selections
        chairo1_dropdown.set("")
        chairo2_dropdown.set("")
        test_dropdown.set("")
        ids_entry.delete(0, tk.END)

        result_box.delete("1.0", tk.END)

    except Exception as e:
        messagebox.showerror("Error", str(e))


def run_analysis():

    if df is None:
        messagebox.showwarning("No File", "Please upload an Excel file first.")
        return

    chairo1 = chairo1_dropdown.get()
    chairo2 = chairo2_dropdown.get()
    test_type = test_dropdown.get()

    if not chairo1 or not chairo2 or not test_type:
        messagebox.showwarning(
            "Missing Input",
            "Please select both chiropractor columns and test type."
        )
        return

    ids = ids_entry.get()
    ids = [int(x) for x in ids.split(",")] if ids else None

    results = reliability_analysis(df, chairo1, chairo2, test_type, ids)

    table_text = results["table"].to_string()

    output = f"""
Percent Agreement: {results['agreement']} %

Cohen's Kappa: {results['kappa']}

Interpretation: {results['interpretation']}

Contingency Table
{table_text}

95% Confidence Interval
{results['ci']}
"""

    result_box.delete("1.0", tk.END)
    result_box.insert(tk.END, output)


root = tk.Tk()
root.title("Chiropractor Reliability Tool")
root.geometry("650x600")


title = tk.Label(
    root,
    text="Chiropractor Reliability Analysis Tool",
    font=("Arial",14,"bold")
)
title.pack(pady=10)


tk.Button(
    root,
    text="Upload Excel File",
    command=load_file
).pack()


file_label = tk.Label(root, text="No file uploaded", fg="gray")
file_label.pack(pady=5)


tk.Label(root, text="Chairo1 Column").pack()
chairo1_dropdown = ttk.Combobox(root)
chairo1_dropdown.pack()


tk.Label(root, text="Chairo2 Column").pack()
chairo2_dropdown = ttk.Combobox(root)
chairo2_dropdown.pack()


tk.Label(root, text="Test Type").pack()
test_dropdown = ttk.Combobox(
    root,
    values=["LL_P1","LL_P2","LL_DTT","SR"]
)
test_dropdown.pack()


tk.Label(root, text="IDs to remove (optional)").pack()
ids_entry = tk.Entry(root)
ids_entry.pack()


tk.Button(
    root,
    text="Run Analysis",
    command=run_analysis
).pack(pady=10)


result_box = tk.Text(root, height=20, width=75)
result_box.pack(pady=10)


root.mainloop()