import os
import random
import pandas as pd
import hotkoffee as hk

CSV_PATH = "examples/sample_inventory.csv"

# 1. Initialize CSV file if not exists
if not os.path.exists(CSV_PATH):
    initial_df = pd.DataFrame([
        {"ID": 101, "Product": "Espresso Beans", "Category": "Coffee", "Price": 14.99, "Stock": 45},
        {"ID": 102, "Product": "Arabica Roast", "Category": "Coffee", "Price": 18.50, "Stock": 30},
        {"ID": 103, "Product": "Oat Milk 1L", "Category": "Dairy", "Price": 3.99, "Stock": 120},
        {"ID": 104, "Product": "Vanilla Syrup", "Category": "Flavor", "Price": 8.25, "Stock": 15}
    ])
    initial_df.to_csv(CSV_PATH, index=False)

# 2. Reactive Data State
inventory_state = hk.read_csv(CSV_PATH)
status_message = hk.state("Ready. Edit cells inline, export a copy from the table, or save back to the source file.")

def save_data():
    try:
        hk.save_csv(inventory_state, CSV_PATH)
        status_message.value = f"Saved successfully to {CSV_PATH}"
    except Exception as e:
        status_message.value = f"Error saving: {e}"

def add_product():
    products = ["Caramel Syrup", "Cold Brew Beans", "Matcha Powder", "Hazelnut Syrup"]
    new_item = {
        "ID": random.randint(105, 999),
        "Product": random.choice(products),
        "Category": "Beverage",
        "Price": round(random.uniform(4.0, 20.0), 2),
        "Stock": random.randint(10, 100)
    }
    df = inventory_state.value
    updated_df = pd.concat([df, pd.DataFrame([new_item])], ignore_index=True)
    inventory_state.value = updated_df
    status_message.value = f"Added product '{new_item['Product']}'"

# 3. Clean SaaS Layout
with hk.card():
    hk.text('<div class="hk-title">CSV Inventory Manager</div>')
    hk.text('<div class="hk-subtitle">', status_message, '</div>')
    hk.break_()

    # Editable Table
    tbl = hk.table(
        inventory_state,
        editable=True,
        exportable=True,
        save_path="sample_inventory.csv",
    )

    hk.break_()
    with hk.row():
        hk.button("Save Back to Source File", on_click=save_data)
        hk.button("Add New Product", on_click=add_product)

if __name__ == "__main__":
    hk.run(open_browser=False)
