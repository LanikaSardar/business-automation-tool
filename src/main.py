
import pandas as pd
import logging
from pathlib import Path


# ==========================================
# 1. PROJECT CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_FILE = BASE_DIR / "data" / "sales_data.csv"
OUTPUT_FILE = BASE_DIR / "output" / "cleaned_sales.csv"

LOG_DIR = BASE_DIR / "logs"
LOG_DIR.mkdir(parents=True, exist_ok=True)

LOG_FILE = LOG_DIR / "app.log"

logging.basicConfig(
    filename=LOG_FILE,
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    encoding="utf-8"
)


# ==========================================
# 2. READ SALES DATA
# ==========================================

def read_sales_data(file_path):

    try:
        file_path = Path(file_path)
        extension = file_path.suffix.lower()

        if extension == ".csv":
            data = pd.read_csv(file_path)

        elif extension in [".xlsx", ".xls"]:
            data = pd.read_excel(file_path)

        elif extension == ".json":
            data = pd.read_json(file_path)

        else:
            raise ValueError("Unsupported file format")

        logging.info(f"Successfully loaded file: {file_path.name}")
        return data

    except Exception as e:
        logging.error(f"Error reading file: {e}")
        raise

# ==========================================
# 3. DATA VALIDATION
# ==========================================

def validate_sales_data(data):

    logging.info("Starting data validation.")

    required_columns = [
        "order_id", "customer", "product", "quantity", "price"
    ]

    missing_columns = [
        column for column in required_columns
        if column not in data.columns
    ]

    if missing_columns:
        logging.error("Required columns missing: %s", missing_columns)
        print("Missing columns:", missing_columns)
        return False

    logging.info("Required column validation successful.")

    # Duplicate detection
    duplicate_orders = data[
        data.duplicated(subset=["order_id"], keep=False)
    ]

    print("\n--- DUPLICATE RECORDS ---")
    print("Duplicate orders:", len(duplicate_orders))

    if not duplicate_orders.empty:
        print(duplicate_orders)
        logging.warning(
            "Duplicate order IDs detected. Records: %s",
            len(duplicate_orders)
        )
    else:
        logging.info("No duplicate order IDs detected.")

    # Missing values
    print("\n--- MISSING VALUES ---")
    print(data[required_columns].isnull().sum())

    # Missing customer and product names
    missing_names = data[
        data["customer"].isnull() |
        data["product"].isnull() |
        (data["customer"].astype(str).str.strip() == "") |
        (data["product"].astype(str).str.strip() == "")
    ]

    print("Missing customer/product names:", len(missing_names))

    if not missing_names.empty:
        print("\nInvalid name records:")
        print(missing_names)

        logging.warning(
            "Missing customer/product names: %s",
            len(missing_names)
        )

    # Invalid quantities
    invalid_quantity = data[data["quantity"] <= 0]

    # Invalid prices
    invalid_price = data[data["price"] < 0]

    print("\n--- INVALID RECORDS ---")
    print("Invalid quantities:", len(invalid_quantity))
    print("Invalid prices:", len(invalid_price))

    if not invalid_quantity.empty:
        print("\nInvalid quantity records:")
        print(invalid_quantity)

        logging.warning(
            "Invalid quantities detected: %s",
            len(invalid_quantity)
        )

    if not invalid_price.empty:
        print("\nInvalid price records:")
        print(invalid_price)

        logging.warning(
            "Invalid prices detected: %s",
            len(invalid_price)
        )

    logging.info("Data validation completed.")

    return True


# ==========================================
# 4. CLEAN SALES DATA
# ==========================================

def clean_sales_data(data):

    logging.info("Starting data cleaning.")

    original_count = len(data)

    # Remove missing customer and product names
    cleaned_data = data.dropna(
        subset=["customer", "product"]
    )

    # Remove empty names
    cleaned_data = cleaned_data[
        (cleaned_data["customer"].astype(str).str.strip() != "") &
        (cleaned_data["product"].astype(str).str.strip() != "")
    ]

    # Remove invalid quantities and prices
    cleaned_data = cleaned_data[
        (cleaned_data["quantity"] > 0) &
        (cleaned_data["price"] >= 0)
    ]

    # Remove duplicate order IDs
    cleaned_data = cleaned_data.drop_duplicates(
        subset=["order_id"],
        keep="first"
    )

    cleaned_data = cleaned_data.copy()

    rejected_count = original_count - len(cleaned_data)

    logging.info(
        "Data cleaning completed. Original: %s, Cleaned: %s, Rejected: %s",
        original_count,
        len(cleaned_data),
        rejected_count
    )

    return cleaned_data


# ==========================================
# 5. EXPORT CLEANED DATA
# ==========================================
def export_cleaned_data(data):

    try:
        data = data.copy()
        data["total_amount"] = data["quantity"] * data["price"]

        output_dir = BASE_DIR / "output"
        output_dir.mkdir(parents=True, exist_ok=True)

        csv_file = output_dir / "cleaned_sales.csv"
        excel_file = output_dir / "cleaned_sales.xlsx"
        json_file = output_dir / "cleaned_sales.json"

        data.to_csv(csv_file, index=False)
        data.to_excel(excel_file, index=False)
        data.to_json(json_file, orient="records", indent=4)

        logging.info("Cleaned data exported in CSV, Excel and JSON formats")

        print(f"CSV Exported: {csv_file}")
        print(f"Excel Exported: {excel_file}")
        print(f"JSON Exported: {json_file}")

    except Exception as e:
        logging.error(f"Export failed: {e}")
        raise

# ==========================================
# 6. SALES ANALYSIS
# ==========================================

def analyze_sales(data):

    if data.empty:
        print("No valid sales records available.")
        logging.warning("Sales analysis skipped: empty dataset")
        return

    data = data.copy()
    data["total_amount"] = data["quantity"] * data["price"]

    # Calculate business metrics
    total_revenue = data["total_amount"].sum()
    total_orders = len(data)
    average_order_value = total_revenue / total_orders

    # Product-wise revenue
    product_revenue = (
        data.groupby("product")["total_amount"]
        .sum()
        .sort_values(ascending=False)
    )

    top_product = product_revenue.idxmax()

    # Generate text report
    report = f"""
========== SALES BUSINESS REPORT ==========

Total Orders: {total_orders}
Total Revenue: Rs. {total_revenue:,.2f}
Average Order Value: Rs. {average_order_value:,.2f}
Top Selling Product: {top_product}

Product-wise Revenue:
{product_revenue.to_string()}

===========================================
"""

    print(report)

    output_dir = BASE_DIR / "output"
    output_dir.mkdir(parents=True, exist_ok=True)

    # Export text report
    report_file = output_dir / "sales_report.txt"
    report_file.write_text(report, encoding="utf-8")

    # Generate structured summary
    summary_data = pd.DataFrame([
        {"Metric": "Total Orders", "Value": total_orders},
        {"Metric": "Total Revenue", "Value": total_revenue},
        {"Metric": "Average Order Value", "Value": average_order_value},
        {"Metric": "Top Selling Product", "Value": top_product}
    ])

    # Export summary CSV
    summary_file = output_dir / "sales_summary.csv"
    summary_data.to_csv(summary_file, index=False)

    logging.info("Sales text report generated successfully")
    logging.info("Sales summary CSV generated successfully")

    print(f"Text Report Saved: {report_file}")
    print(f"Summary CSV Saved: {summary_file}")


# ==========================================
# 7. MAIN APPLICATION
# ==========================================

def main():

    try:
        logging.info("========== APPLICATION STARTED ==========")

        # Read data
        sales_data = read_sales_data(INPUT_FILE)

        if sales_data is None:
            return

        original_data = sales_data.copy()

        print("\n--- ORIGINAL SALES RECORDS ---")
        print(sales_data)

        # Validate data
        if not validate_sales_data(sales_data):
            logging.error("Application stopped due to validation failure.")
            return

        # Clean data
        sales_data = clean_sales_data(sales_data)

        print("\n--- CLEANED SALES DATA ---")
        print(sales_data)

        # Data quality summary
        print("\n--- DATA QUALITY SUMMARY ---")
        print(f"Original records: {len(original_data)}")
        print(f"Cleaned records: {len(sales_data)}")
        print(
            f"Rejected records: "
            f"{len(original_data) - len(sales_data)}"
        )

        # Export cleaned data
        export_cleaned_data(sales_data)

        # Analyze sales
        analyze_sales(sales_data)

        logging.info("========== APPLICATION COMPLETED ==========")

    except Exception:
        logging.exception("Unexpected application failure.")
        print("Application failed. Check logs/app.log for details.")


if __name__ == "__main__":
    main()
