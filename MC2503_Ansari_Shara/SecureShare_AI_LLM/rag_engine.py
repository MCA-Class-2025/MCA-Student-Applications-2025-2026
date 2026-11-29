
import os
from pathlib import Path


class RAGEngine:

    def __init__(self, dataset_path=None):

        # ----------------------------------
        # Project Paths
        # ----------------------------------

        self.base_dir = Path(__file__).resolve().parent

        # Locate existing knowledge_base folder
        knowledge_paths = [
            self.base_dir / "knowledge_base",
            self.base_dir.parent / "knowledge_base",
            Path.cwd() / "knowledge_base"
        ]

        self.folder = str(next(
            (path for path in knowledge_paths if path.is_dir()),
            knowledge_paths[0]
        ))

        # ----------------------------------
        # Fused Dataset Configuration
        # ----------------------------------

        self.dataset_name = "SecureShare_Final_Fused_Dataset.xlsx"

        if dataset_path:
            self.dataset_path = Path(dataset_path)
        else:
            dataset_paths = [
                self.base_dir / self.dataset_name,
                self.base_dir.parent / self.dataset_name,
                self.base_dir.parent.parent / self.dataset_name,
                self.base_dir / "data" / self.dataset_name,
                self.base_dir.parent / "data" / self.dataset_name,
                Path.cwd() / self.dataset_name,
                Path.cwd() / "data" / self.dataset_name
            ]

            self.dataset_path = next(
                (path for path in dataset_paths if path.is_file()),
                dataset_paths[0]
            )

        # Dataset is loaded only when required
        self.fused_data = None

    # ==================================
    # EXISTING POLICY RETRIEVAL
    # ==================================

    def get_policy(self, user):

        knowledge = ""

        # ----------------------------------
        # Risk Level Policy
        # ----------------------------------

        threat = user["threat_level"]

        if threat == "Low":
            files = ["low_risk_policy.txt"]

        elif threat == "Medium":
            files = ["medium_risk_policy.txt"]

        else:
            files = ["high_risk_policy.txt"]

        # ----------------------------------
        # Failed Login Policy
        # ----------------------------------

        if user["failed_attempts"] >= 3:
            files.append("failed_login_policy.txt")

        # ----------------------------------
        # Long Session Policy
        # ----------------------------------

        if user["session_duration"] >= 1200:
            files.append("long_session_policy.txt")

        # ----------------------------------
        # Blocked User Policy
        # ----------------------------------

        if user["blocked"]:
            files.append("blocked_user_policy.txt")

        # ----------------------------------
        # Recommendation Policy
        # ----------------------------------

        files.append("recommendation_policy.txt")

        # ----------------------------------
        # Retrieve Knowledge
        # ----------------------------------

        for file in files:

            path = os.path.join(self.folder, file)

            with open(path, "r", encoding="utf-8") as f:

                knowledge += f.read()
                knowledge += "\n\n"

        return knowledge

    # ==================================
    # NEW: LOAD FUSED DATASET
    # ==================================

    def load_fused_dataset(self):

        if self.fused_data is not None:
            return self.fused_data

        if not self.dataset_path.is_file():
            raise FileNotFoundError(
                f"Fused dataset not found: {self.dataset_path}\n"
                "Place SecureShare_Final_Fused_Dataset.xlsx "
                "in the project root or provide its full path."
            )

        try:
            import pandas as pd

            self.fused_data = pd.read_excel(
                self.dataset_path,
                dtype={"ip_address": "string"}
            )

        except ImportError as e:
            raise ImportError(
                "Pandas and openpyxl are required to read the Excel dataset. "
                "Install them using: pip install pandas openpyxl"
            ) from e

        if "ip_address" not in self.fused_data.columns:
            raise ValueError(
                "The fused dataset does not contain the required "
                "'ip_address' column."
            )

        # Standardise IP addresses for accurate matching
        self.fused_data["ip_address"] = (
            self.fused_data["ip_address"]
            .astype("string")
            .str.strip()
        )

        return self.fused_data

    # ==================================
    # NEW: RETRIEVE RECORDS BY IP
    # ==================================

    def get_fused_ip_records(self, ip_address):

        if not ip_address:
            return []

        search_ip = str(ip_address).strip()

        if not search_ip:
            return []

        # Load the dataset
        df = self.load_fused_dataset()

        # Find all records matching the IP address
        matching_records = df[
            df["ip_address"].str.casefold() == search_ip.casefold()
        ]

        if matching_records.empty:
            return []

        records = []

        # Convert matching rows into dictionaries
        for _, row in matching_records.iterrows():

            record = {}

            for column, value in row.items():

                # Preserve missing values as None
                if value is None:
                    record[column] = None
                    continue

                try:
                    import pandas as pd

                    if pd.isna(value):
                        record[column] = None
                        continue

                except (TypeError, ValueError):
                    pass

                # Convert timestamps into readable strings
                if hasattr(value, "isoformat"):
                    value = value.isoformat()

                # Convert NumPy scalar values into Python values
                elif hasattr(value, "item"):
                    value = value.item()

                record[column] = value

            records.append(record)

        return records
