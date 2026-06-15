from pathlib import Path

import pandas as pd

from model.config import get_dataset_path, is_development_mode

REQUIRED_COLUMNS = [
    "InvoiceNo",
    "StockCode",
    "Description",
    "Quantity",
    "InvoiceDate",
    "UnitPrice",
    "CustomerID",
    "Country",
]

DATASET_PATH = get_dataset_path()


class DatasetLoader:
    """Loads and preprocesses retail Excel datasets (mock or production)."""

    def __init__(self):
        self._raw_data: pd.DataFrame | None = None
        self._clean_data: pd.DataFrame | None = None
        self._path_override: Path | None = None
        self._sheet_names: list[str] | None = None

    def reset(self) -> None:
        self._raw_data = None
        self._clean_data = None
        self._path_override = None
        self._sheet_names = None

    def use_dataset_path(self, path: Path) -> None:
        self._raw_data = None
        self._clean_data = None
        self._path_override = path
        self._sheet_names = None

    def _resolve_dataset_path(self) -> Path:
        if self._path_override is not None:
            return self._path_override
        return get_dataset_path()

    def _read_excel_sheet(self, sheet_name: str | None = None) -> pd.DataFrame:
        path = self._resolve_dataset_path()
        return pd.read_excel(path, sheet_name=sheet_name)

    def _get_sheet_names(self) -> list[str]:
        if self._sheet_names is None:
            path = self._resolve_dataset_path()
            excel_file = pd.ExcelFile(path)
            self._sheet_names = excel_file.sheet_names
        return self._sheet_names

    def _has_sheet(self, name: str) -> bool:
        return name in self._get_sheet_names()

    def load_dataset(self) -> dict:
        try:
            path = self._resolve_dataset_path()
            if not path.exists():
                return {
                    "success": False,
                    "message": f"Dataset file not found at: {path}",
                }

            sheet_names = self._get_sheet_names()
            if "Purchases" in sheet_names:
                df = self._read_excel_sheet("Purchases")
            else:
                df = self._read_excel_sheet(sheet_names[0])

            missing_columns = [col for col in REQUIRED_COLUMNS if col not in df.columns]
            if missing_columns:
                return {
                    "success": False,
                    "message": f"Dataset is missing required columns: {', '.join(missing_columns)}",
                }

            if df.empty:
                return {"success": False, "message": "Dataset file is empty."}

            self._raw_data = df
            return {
                "success": True,
                "message": "Dataset loaded successfully",
                "data": {"rows": len(df), "columns": list(df.columns)},
            }
        except Exception as exc:
            return {
                "success": False,
                "message": f"Failed to load dataset: {exc}",
            }

    def clean_dataset(self) -> dict:
        if self._raw_data is None:
            load_result = self.load_dataset()
            if not load_result["success"]:
                return load_result

        try:
            df = self._raw_data.copy()

            # Remove cancelled invoices (InvoiceNo starts with 'C').
            df = df[~df["InvoiceNo"].astype(str).str.startswith("C")]

            # Remove rows with missing CustomerID.
            df = df.dropna(subset=["CustomerID"])

            # Remove invalid or negative Quantity.
            df["Quantity"] = pd.to_numeric(df["Quantity"], errors="coerce")
            df = df.dropna(subset=["Quantity"])
            df = df[df["Quantity"] > 0]

            # Remove invalid or negative UnitPrice.
            df["UnitPrice"] = pd.to_numeric(df["UnitPrice"], errors="coerce")
            df = df.dropna(subset=["UnitPrice"])
            df = df[df["UnitPrice"] > 0]

            # Convert InvoiceDate to datetime.
            df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"], errors="coerce")
            df = df.dropna(subset=["InvoiceDate"])

            # Create TotalPrice column.
            df["TotalPrice"] = df["Quantity"] * df["UnitPrice"]

            # Normalize text fields.
            df["StockCode"] = df["StockCode"].astype(str).str.strip()
            df["Description"] = df["Description"].astype(str).str.strip()
            df["InvoiceNo"] = df["InvoiceNo"].astype(str).str.strip()
            df["Country"] = df["Country"].fillna("Unknown").astype(str).str.strip()
            df["CustomerID"] = df["CustomerID"].astype(int).astype(str)

            if df.empty:
                return {
                    "success": False,
                    "message": "No valid rows remain after cleaning the dataset.",
                }

            self._clean_data = df.reset_index(drop=True)
            return {
                "success": True,
                "message": "Dataset cleaned successfully",
                "data": {"valid_rows": len(self._clean_data)},
            }
        except Exception as exc:
            return {
                "success": False,
                "message": f"Failed to clean dataset: {exc}",
            }

    def get_clean_data(self) -> dict:
        if self._clean_data is None:
            clean_result = self.clean_dataset()
            if not clean_result["success"]:
                return clean_result

        return {
            "success": True,
            "message": "Clean dataset retrieved successfully",
            "data": self._clean_data,
        }

    def get_dataset_summary(self) -> dict:
        if self._raw_data is None:
            load_result = self.load_dataset()
            if not load_result["success"]:
                return load_result

        clean_result = self.clean_dataset()
        if not clean_result["success"]:
            return clean_result

        df = self._clean_data
        summary = {
            "total_rows": len(self._raw_data),
            "valid_rows": len(df),
            "unique_products": df["StockCode"].nunique(),
            "unique_customers": df["CustomerID"].nunique(),
            "unique_transactions": df["InvoiceNo"].nunique(),
            "total_sales": round(float(df["TotalPrice"].sum()), 2),
        }

        return {
            "success": True,
            "message": "Dataset summary generated successfully",
            "data": summary,
        }

    def get_products_from_dataset(self) -> dict:
        if self._has_sheet("Products"):
            try:
                products = self._read_excel_sheet("Products")
                column_map = {
                    "product_code": "product_code",
                    "product_name": "product_name",
                    "category": "category",
                    "brand": "brand",
                    "unit_price": "unit_price",
                    "rating": "rating",
                    "stock_quantity": "stock_quantity",
                }
                missing = [col for col in column_map if col not in products.columns]
                if missing:
                    return {
                        "success": False,
                        "message": f"Products sheet is missing columns: {', '.join(missing)}",
                    }

                products = products[list(column_map.keys())].copy()
                products["product_code"] = products["product_code"].astype(str)
                products["product_name"] = products["product_name"].astype(str)
                products["category"] = products["category"].fillna("General").astype(str)
                products["brand"] = products["brand"].fillna("Unknown").astype(str)
                products["unit_price"] = pd.to_numeric(products["unit_price"], errors="coerce").round(2)
                products["rating"] = pd.to_numeric(products["rating"], errors="coerce").fillna(4.0)
                products["stock_quantity"] = (
                    pd.to_numeric(products["stock_quantity"], errors="coerce")
                    .fillna(1)
                    .astype(int)
                    .clip(lower=1)
                )

                return {
                    "success": True,
                    "message": "Products loaded from master sheet",
                    "data": products.to_dict(orient="records"),
                }
            except Exception as exc:
                return {
                    "success": False,
                    "message": f"Failed to load Products sheet: {exc}",
                }

        clean_result = self.get_clean_data()
        if not clean_result["success"]:
            return clean_result

        df = clean_result["data"]
        products = (
            df.groupby(["StockCode", "Description"], as_index=False)
            .agg(
                unit_price=("UnitPrice", "mean"),
                stock_quantity=("Quantity", "sum"),
            )
            .rename(columns={"StockCode": "product_code", "Description": "product_name"})
        )
        products["category"] = "General"
        products["brand"] = "Unknown"
        products["rating"] = 4.0
        products["stock_quantity"] = products["stock_quantity"].astype(int).clip(lower=1)
        products["unit_price"] = products["unit_price"].round(2)

        return {
            "success": True,
            "message": "Products extracted from dataset",
            "data": products.to_dict(orient="records"),
        }

    def get_customers_from_dataset(self) -> dict:
        if self._has_sheet("Customers"):
            try:
                customers = self._read_excel_sheet("Customers")
                column_map = {
                    "customer_code": "customer_code",
                    "full_name": "full_name",
                    "email": "email",
                    "phone": "phone",
                    "address": "address",
                }
                missing = [col for col in column_map if col not in customers.columns]
                if missing:
                    return {
                        "success": False,
                        "message": f"Customers sheet is missing columns: {', '.join(missing)}",
                    }

                customers = customers[list(column_map.keys())].copy()
                customers["customer_code"] = customers["customer_code"].astype(str)
                customers["full_name"] = customers["full_name"].astype(str)
                customers["email"] = customers["email"].fillna("").astype(str)
                customers["phone"] = customers["phone"].fillna("").astype(str)
                customers["address"] = customers["address"].fillna("Unknown").astype(str)

                return {
                    "success": True,
                    "message": "Customers loaded from master sheet",
                    "data": customers.to_dict(orient="records"),
                }
            except Exception as exc:
                return {
                    "success": False,
                    "message": f"Failed to load Customers sheet: {exc}",
                }

        clean_result = self.get_clean_data()
        if not clean_result["success"]:
            return clean_result

        df = clean_result["data"]
        customers = (
            df.groupby("CustomerID", as_index=False)
            .agg(address=("Country", "first"))
            .rename(columns={"CustomerID": "customer_code"})
        )
        customers["full_name"] = "Customer " + customers["customer_code"]
        customers["email"] = ""
        customers["phone"] = ""

        return {
            "success": True,
            "message": "Customers extracted from dataset",
            "data": customers.to_dict(orient="records"),
        }

    def get_purchases_from_dataset(self) -> dict:
        clean_result = self.get_clean_data()
        if not clean_result["success"]:
            return clean_result

        df = clean_result["data"]
        purchases = df[
            [
                "InvoiceNo",
                "CustomerID",
                "StockCode",
                "Quantity",
                "UnitPrice",
                "TotalPrice",
                "InvoiceDate",
            ]
        ].rename(
            columns={
                "InvoiceNo": "invoice_no",
                "CustomerID": "customer_code",
                "StockCode": "product_code",
                "Quantity": "quantity",
                "UnitPrice": "unit_price",
                "TotalPrice": "total_price",
                "InvoiceDate": "purchase_date",
            }
        )

        return {
            "success": True,
            "message": "Purchases extracted from dataset",
            "data": purchases.to_dict(orient="records"),
        }

    @staticmethod
    def get_active_dataset_name() -> str:
        return get_dataset_path().name

    @staticmethod
    def is_using_mock_dataset() -> bool:
        return is_development_mode()
