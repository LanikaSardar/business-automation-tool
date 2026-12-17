
import pandas as pd
from src.main import clean_sales_data
from src import main


def test_clean_sales_data():
    data = pd.DataFrame({
        "order_id": [101, 102, 103, 101],
        "customer": ["Arun", "Priya", "Rahul", "Arun"],
        "product": ["Laptop", "Mouse", "Keyboard", "Laptop"],
        "quantity": [2, 3, 0, 2],
        "price": [45000, 500, 1500, 45000]
    })

    cleaned = clean_sales_data(data)

    assert len(cleaned) == 2
    assert cleaned["order_id"].is_unique
    assert (cleaned["quantity"] > 0).all()


def test_sales_revenue_calculation():
    data = pd.DataFrame({
        "quantity": [2, 3, 1],
        "price": [100, 50, 200]
    })

    data["total_amount"] = data["quantity"] * data["price"]

    assert data["total_amount"].sum() == 550


def test_invalid_price_removal():
    data = pd.DataFrame({
        "order_id": [101, 102, 103],
        "customer": ["Arun", "Priya", "Rahul"],
        "product": ["Laptop", "Mouse", "Keyboard"],
        "quantity": [2, 3, 1],
        "price": [45000, -500, 1500]
    })

    cleaned = clean_sales_data(data)

    assert len(cleaned) == 2
    assert (cleaned["price"] >= 0).all()


def test_missing_customer_removal():
    data = pd.DataFrame({
        "order_id": [101, 102, 103],
        "customer": ["Arun", None, "Rahul"],
        "product": ["Laptop", "Mouse", "Keyboard"],
        "quantity": [2, 3, 1],
        "price": [45000, 500, 1500]
    })

    cleaned = clean_sales_data(data)

    assert len(cleaned) == 2
    assert cleaned["customer"].notnull().all()


def test_negative_quantity_removal():
    data = pd.DataFrame({
        "order_id": [101, 102, 103],
        "customer": ["Arun", "Priya", "Rahul"],
        "product": ["Laptop", "Mouse", "Keyboard"],
        "quantity": [2, -3, 1],
        "price": [45000, 500, 1500]
    })

    cleaned = clean_sales_data(data)

    assert len(cleaned) == 2
    assert (cleaned["quantity"] > 0).all()


def test_negative_price_removal():
    data = pd.DataFrame({
        "order_id": [101, 102, 103],
        "customer": ["Arun", "Priya", "Rahul"],
        "product": ["Laptop", "Mouse", "Keyboard"],
        "quantity": [2, 3, 1],
        "price": [45000, -500, 1500]
    })

    cleaned = clean_sales_data(data)

    assert len(cleaned) == 2
    assert (cleaned["price"] >= 0).all()


def test_empty_sales_data():
    data = pd.DataFrame({
        "order_id": [],
        "customer": [],
        "product": [],
        "quantity": [],
        "price": []
    })

    cleaned = clean_sales_data(data)

    assert len(cleaned) == 0
    assert cleaned.empty


def test_blank_product_removal():
    data = pd.DataFrame({
        "order_id": [101, 102, 103],
        "customer": ["Arun", "Priya", "Rahul"],
        "product": ["Laptop", "   ", "Keyboard"],
        "quantity": [2, 3, 1],
        "price": [45000, 500, 1500]
    })

    cleaned = clean_sales_data(data)

    assert len(cleaned) == 2
    assert cleaned["product"].str.strip().ne("").all()


def test_missing_product_removal():
    data = pd.DataFrame({
        "order_id": [101, 102, 103],
        "customer": ["Arun", "Priya", "Rahul"],
        "product": ["Laptop", None, "Keyboard"],
        "quantity": [2, 3, 1],
        "price": [45000, 500, 1500]
    })

    cleaned = clean_sales_data(data)

    assert len(cleaned) == 2
    assert cleaned["product"].notnull().all()


def test_duplicate_order_removal():
    data = pd.DataFrame({
        "order_id": [101, 102, 101],
        "customer": ["Arun", "Priya", "Rahul"],
        "product": ["Laptop", "Mouse", "Keyboard"],
        "quantity": [2, 3, 1],
        "price": [45000, 500, 1500]
    })

    cleaned = clean_sales_data(data)

    assert len(cleaned) == 2
    assert cleaned["order_id"].is_unique
    assert cleaned.iloc[0]["customer"] == "Arun"


def test_excel_export(tmp_path):
    data = pd.DataFrame({
        "order_id": [101, 102],
        "customer": ["Arun", "Priya"],
        "product": ["Laptop", "Mouse"],
        "quantity": [2, 3],
        "price": [45000, 500]
    })

    output_file = tmp_path / "test_sales.xlsx"
    data["total_amount"] = data["quantity"] * data["price"]
    data.to_excel(output_file, index=False)

    exported = pd.read_excel(output_file)

    assert len(exported) == 2
    assert exported["total_amount"].sum() == 91500
    assert exported["order_id"].is_unique


def test_sales_report_generation(tmp_path, monkeypatch):
    data = pd.DataFrame({
        "order_id": [101, 102],
        "customer": ["Arun", "Priya"],
        "product": ["Laptop", "Mouse"],
        "quantity": [2, 3],
        "price": [45000, 500]
    })

    monkeypatch.setattr(main, "BASE_DIR", tmp_path)

    main.analyze_sales(data)

    report_file = tmp_path / "output" / "sales_report.txt"
    summary_file = tmp_path / "output" / "sales_summary.csv"

    assert report_file.exists()
    assert summary_file.exists()

    summary = pd.read_csv(summary_file, dtype=str)

    revenue = float(
        summary.loc[summary["Metric"] == "Total Revenue", "Value"].iloc[0]
    )

    orders = int(
        summary.loc[summary["Metric"] == "Total Orders", "Value"].iloc[0]
    )

    assert revenue == 91500
    assert orders == 2
