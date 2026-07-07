# 📦 Inventory Management Dashboard

An interactive dashboard built with **Streamlit** and **Plotly** for tracking stock levels,
flagging low-stock/out-of-stock risks, and analyzing inventory value by category and supplier.

---

## 📁 Project Structure

```
inventory_dashboard/
├── app.py                      # Main Streamlit application
├── requirements.txt            # Python dependencies
├── data/
│   └── sample_inventory.csv    # Sample dataset (used if no file is uploaded)
└── README.md                   # This file
```

---

## ✅ Prerequisites

- Python 3.9+ installed
- VS Code installed

Check your Python version:
```bash
python --version
```

---

## 🚀 Step-by-Step Setup in VS Code

### 1. Unzip and open the project
Unzip the downloaded folder so you get a single `inventory_dashboard` folder (no nested
duplicate folder). In VS Code: `File → Open Folder → select "inventory_dashboard"`.

### 2. Open a terminal
`Terminal → New Terminal`

### 3. Create and activate a virtual environment
```bash
python -m venv venv
```

Activate it:
- **Windows (PowerShell):** `venv\Scripts\Activate.ps1`
- **Windows (cmd):** `venv\Scripts\activate.bat`
- **Mac/Linux:** `source venv/bin/activate`

You should see `(venv)` at the start of your terminal prompt.

### 4. Install dependencies
```bash
pip install -r requirements.txt
```
> If this fails on a very new Python version, install unpinned instead:
> `pip install streamlit pandas plotly`

### 5. Run the app
```bash
python -m streamlit run app.py
```

### 6. View it in your browser
Your terminal will show:
```
Local URL: http://localhost:8501
```
It should open automatically. If not, click the link or paste it into your browser.

---

## 🖱️ Using the Dashboard

1. **Upload your own inventory CSV** from the sidebar, or use the built-in sample dataset.
2. **Map your columns** — the sidebar lets you tell the app which column is Item Name,
   Category, Supplier, Quantity, Reorder Level, and Unit Price (auto-detected when possible).
3. **Filter** by Category, Supplier, or Stock Status.
4. View:
   - KPI cards: total SKUs, total units, inventory value, low-stock count, out-of-stock count
   - 🚨 Low stock / out-of-stock alert table (color-coded)
   - Stock levels bar chart (top N items by quantity)
   - Stock status distribution pie chart
   - Category analysis: inventory value & total units by category
   - Supplier analysis: inventory value & SKU count by supplier
   - Inventory valuation treemap (Category → Supplier → Item)
   - Full sortable inventory table
5. Click **"Download Inventory Report as CSV"** to export the filtered results.

---

## 📄 Expected CSV Format (for your own data)

| Column         | Required? | Purpose                                  |
|-----------------|-----------|-------------------------------------------|
| Item Name       | Yes       | Name of the product/SKU                   |
| Category        | Yes       | Product category                          |
| Supplier        | Yes       | Supplier/vendor name                      |
| Quantity        | Yes       | Current stock on hand                     |
| Reorder Level   | Yes       | Threshold below which stock is "low"      |
| Unit Price      | Yes       | Price per unit (used for valuation)       |

Column names don't need to match exactly — use the sidebar's column-mapping
dropdowns to point the app at whichever columns your file actually has.

Example:
```csv
Item ID,Item Name,Category,Supplier,Quantity,Reorder Level,Unit Price,Last Restocked
INV001,Wireless Mouse,Electronics,TechSource Ltd,120,30,499,2026-06-01
```

---

## 🛑 Stopping the app
In the terminal, press `Ctrl + C`. Deactivate the environment afterward with `deactivate`.

---

## 🔧 Troubleshooting

- **`streamlit: command not found`** → Use `python -m streamlit run app.py` instead of
  `streamlit run app.py` — this works even if PATH isn't set up correctly.
- **`No module named streamlit`** → Your virtual environment isn't active. Reactivate it
  (see Step 3) before installing/running anything.
- **Port already in use** → `python -m streamlit run app.py --server.port 8502`
- **KeyError on a column name** → Double-check the column mapping dropdowns in the sidebar
  match your actual CSV headers.

---

## 🧩 Tech Stack

- [Streamlit](https://streamlit.io/) — dashboard UI framework
- [Plotly](https://plotly.com/python/) — interactive charts (bar, pie, treemap)
- [Pandas](https://pandas.pydata.org/) — data processing
