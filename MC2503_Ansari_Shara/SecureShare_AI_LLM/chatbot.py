import os
import re

from database import Database
from rag_engine import RAGEngine
from llm_engine import LLMEngine
from virus_total import VirusTotal

class ChatBot:

    def __init__(self):
        pass

    # ==========================================
    # Detect User Intent
    # ==========================================

    def detect_intent(self, question):

        question = question.lower().strip()

        # ==========================================
        # IP Address Security
        # ==========================================

        ip_pattern = r"\b(?:\d{1,3}\.){3}\d{1,3}\b"

        # ==========================================
        # Fused Dataset IP Security
        # ==========================================

        if re.search(ip_pattern, question) and (
            "fused" in question
            or "dataset" in question
            or "combined data" in question
        ):
            return "fused_ip_security"

        if re.search(ip_pattern, question):

            if (
                "ip" in question
                or "security" in question
                or "suspicious" in question
                or "check" in question
                or "located" in question
                or "location" in question
                or "report" in question
            ):
                return "ip_security"

        # ==========================================
        # NVD - Vulnerability Search
        # ==========================================

        if (
            "vulnerability" in question
            or "vulnerabilities" in question
            or "cve" in question
            or "cves" in question
        ):
            return "vulnerability_search"


        # ==========================================
        # MITRE ATT&CK - Technique Search
        # ==========================================

        if (
            "mitre" in question
            or "attack technique" in question
            or "att&ck" in question
            or "technique" in question
            or "tactic" in question
            or "procedure" in question
        ):
            return "attack_technique"


        # MITRE Technique ID
        # Example: T1059, T1059.001


        if re.search(
            r"\bT\d{4}(?:\.\d{3})?\b",
            question.upper()
        ):
            return "attack_technique"


        # ==========================================
        # URL Security
        # ==========================================

        if (
            ("url" in question or "urls" in question
             or "link" in question or "links" in question)
            and (
                "malicious" in question
                or "suspicious" in question
                or "unsafe" in question
                or "security" in question
                or "scan" in question
                or "check" in question
            )
        ):
            return "url_security"


        # ==========================================
        # File Security
        # ==========================================

        if (
            ("file" in question or "files" in question)
            and (
                "malicious" in question
                or "suspicious" in question
                or "virus" in question
                or "scan" in question
                or "safe" in question
                or "security" in question
            )   
        ):
            return "file_security"


        # ==========================================
        # Blocked Users
        # ==========================================

        if "blocked" in question:
            return "blocked_users"


        # ==========================================
        # User Risk
        # ==========================================

        elif "why is" in question or "explain" in question:
            return "user_risk"


        # ==========================================
        # High Risk Users
        # ==========================================

        elif "high risk" in question:
            return "high_risk_users"


        # ==========================================
        # Medium Risk Users
        # ==========================================

        elif "medium risk" in question:
            return "medium_risk_users"


        # ==========================================
        # Low Risk Users
        # ==========================================

        elif "low risk" in question:
            return "low_risk_users"


        # ==========================================
        # Risk Summary
        # ==========================================

        elif "summary" in question:
            return "risk_summary"


        # ==========================================
        # Failed Logins
        # ==========================================

        elif "failed" in question:
            return "failed_logins"


    # ==========================================
    # Unknown
    # ==========================================

        else:
            return "unknown"

    # ==========================================
    # Decide Data Source
    # ==========================================

    def get_data_source(self, intent):

        database_intents = [
            "blocked_users",
            "high_risk_users",
            "medium_risk_users",
            "low_risk_users",
            "risk_summary",
            "failed_logins",
            "user_risk",
            "file_security",
            "url_security"
        ]

        api_intents = [
            "vulnerability_search",
            "attack_technique",
            "ip_security"
        ]

        if intent in database_intents:

            return "database"

        elif intent == "vulnerability_search":

            return "NVD API"

        elif intent == "attack_technique":

            return "MITRE ATT&CK"

        elif intent == "ip_security":

            return "AbuseIPDB + IPinfo"
        
        elif intent == "fused_ip_security":

            return "Fused Dataset (Excel)"

        else:

            return "unknown"

    def extract_username(self, question):

        words = question.split()

        ignore = {
            "why", "is", "explain", "risk", "high",
            "low", "medium", "user", "should",
            "be", "allowed", "access", "give",
            "recommendation", "for", "flagged"
        }

        for word in words:

            clean = word.strip("?,.!")

            # Remove possessive 's
            if clean.endswith("'s"):
                clean = clean[:-2]

            if clean.lower() not in ignore:
                return clean.capitalize()

        return None

    def extract_file_username(self, question):

        words = question.split()

        ignore = {
            "does",
            "do",
            "is",
            "are",
            "has",
            "have",
            "any",
            "file",
            "files",
            "malicious",
            "suspicious",
            "virus",
            "viruses",
            "scan",
            "scanned",
            "safe",
            "unsafe",
            "security",
            "check",
            "for",
            "the",
            "a",
            "an",
            "of",
            "url",
            "urls",
            "link",
            "links",
        }

        for word in words:

            clean = word.strip("?,.!")

            if clean.endswith("'s"):
                clean = clean[:-2]

            if clean.lower() not in ignore:
                return clean.capitalize()

        return None

    # ==========================================
    # Extract IP Address
    # ==========================================

    def extract_ip_address(self, question):

        ip_pattern = (
            r"\b(?:\d{1,3}\.){3}\d{1,3}\b"
        )

        match = re.search(
            ip_pattern,
            question
        )

        if match:

            ip_address = match.group(0)

            # Validate each IP section
            parts = ip_address.split(".")

            if all(
                0 <= int(part) <= 255
                for part in parts
            ):

                return ip_address

        return None
# ==========================================
# Testing
# ==========================================

if __name__ == "__main__":

    bot = ChatBot()
    db = Database()
    rag = RAGEngine()
    llm = LLMEngine()
    vt = VirusTotal()

    print("=" * 60)
    print("File Security Results")
    print("=" * 60)

    while True:

        question = input("\nAsk: ")

        if question.lower() == "exit":
            print("\nGoodbye!")
            break

        intent = bot.detect_intent(question)
        source = bot.get_data_source(intent)

        print("\nIntent      :", intent)
        print("Data Source :", source)

        # ==========================================
        # BLOCKED USERS
        # ==========================================

        if intent == "blocked_users":

            users = db.get_blocked_users()

            print("\nBlocked Users")
            print("-" * 40)

            if len(users) == 0:
                print("No blocked users found.")

            else:

                for user in users:

                    print(
                        f"Username : {user['username']}\n"
                        f"Risk Score : {user['risk_score']}\n"
                        f"Threat Level : {user['threat_level']}\n"
                    )

        # ==========================================
        # HIGH RISK USERS
        # ==========================================

        elif intent == "high_risk_users":

            users = db.get_high_risk_users()

            print("\nHigh Risk Users")
            print("-" * 40)

            if len(users) == 0:
                print("No high risk users found.")

            else:

                for user in users:

                    print(
                        f"Username : {user['username']}\n"
                        f"Risk Score : {user['risk_score']}\n"
                        f"Threat Level : {user['threat_level']}\n"
                    )

        # ==========================================
        # MEDIUM RISK USERS
        # ==========================================

        elif intent == "medium_risk_users":

            users = db.get_medium_risk_users()

            print("\nMedium Risk Users")
            print("-" * 40)

            if len(users) == 0:
                print("No medium risk users found.")

            else:

                for user in users:

                    print(
                        f"Username : {user['username']}\n"
                        f"Risk Score : {user['risk_score']}\n"
                        f"Threat Level : {user['threat_level']}\n"
                    )

        # ==========================================
        # LOW RISK USERS
        # ==========================================

        elif intent == "low_risk_users":

            users = db.get_low_risk_users()

            print("\nLow Risk Users")
            print("-" * 40)

            if len(users) == 0:
                print("No low risk users found.")

            else:

                for user in users:

                    print(
                        f"Username : {user['username']}\n"
                        f"Risk Score : {user['risk_score']}\n"
                        f"Threat Level : {user['threat_level']}\n"
                    )

        # ==========================================
        # RISK SUMMARY
        # ==========================================

        elif intent == "risk_summary":

            summary = db.get_risk_summary()

            print("\nToday's Risk Summary")
            print("-" * 40)

            if len(summary) > 0:

                s = summary[0]

                print(f"Total Users : {s['total_users']}")
                print(f"High Risk : {s['high_risk']}")
                print(f"Medium Risk : {s['medium_risk']}")
                print(f"Low Risk : {s['low_risk']}")

        # ==========================================
        # FAILED LOGINS
        # ==========================================

        elif intent == "failed_logins":

            users = db.get_failed_logins()

            print("\nFailed Login Attempts")
            print("-" * 40)

            if len(users) == 0:
                print("No failed login attempts.")

            else:

                for user in users:

                    print(
                        f"{user['username']} - {user['failed_attempts']} failed attempts"
                    )

        # ==========================================
        # FILE SECURITY
        # ==========================================

        elif intent == "file_security":

            username = bot.extract_file_username(question)

            print("Extracted Username:", username)

            if username is None:

                print("\nPlease specify a username.")

            else:

                files = db.get_user_files(username)

                print("\nFile Security Results")
                print("-" * 40)

                if len(files) == 0:

                    print(f"No files found for user: {username}")

                else:

                    malicious_files = []
                    suspicious_files = []
                    unknown_files = []
                    clean_files = []

                    for file in files:

                        file_path = file["file_path"]

                        # SecureShare uploads folder
                        UPLOAD_FOLDER = r"C:\xampp\htdocs\zero_trust_system\uploads"

                        full_path = os.path.join(
                            UPLOAD_FOLDER,
                            os.path.basename(file_path)
                        )

                        # ----------------------------------
                        # Check if file exists
                        # ----------------------------------

                        if not os.path.exists(full_path):

                            unknown_files.append(file)

                            continue

                        # ----------------------------------
                        # VirusTotal Check
                        # ----------------------------------

                        result = vt.check_file(full_path)

                        # ----------------------------------
                        # Store result
                        # ----------------------------------

                        if not result["found"]:

                            unknown_files.append(file)

                        elif result["malicious"] > 0:

                            malicious_files.append({
                                "file": file,
                                "result": result
                            })

                        elif result["suspicious"] > 0:

                            suspicious_files.append({
                                "file": file,
                                "result": result
                            })

                        else:

                            clean_files.append({
                                "file": file,
                                "result": result
                            })

                    # ==========================================
                    # FINAL CHATBOT RESPONSE
                    # ==========================================

                    print("\nAI Security Assistant")
                    print("-" * 40)

                    print(f"User: {username}")
                    print(f"Total Files: {len(files)}")

                    print(
                        f"Malicious Files: "
                        f"{len(malicious_files)}"
                    )

                    print(
                        f"Suspicious Files: "
                        f"{len(suspicious_files)}"
                    )

                    print(
                        f"Files With No VirusTotal Report: "
                        f"{len(unknown_files)}"
                    )

                    print(
                        f"Files With No Malicious Detection: "
                        f"{len(clean_files)}"
                    )

                    # ==========================================
                    # Malicious Files
                    # ==========================================

                    if malicious_files:

                        print("\nMALICIOUS FILES")
                        print("-" * 40)

                        for item in malicious_files:

                            file = item["file"]
                            result = item["result"]

                            print(
                                f"File: {file['file_name']}"
                            )

                            print(
                                f"VirusTotal Malicious Detections: "
                                f"{result['malicious']}"
                            )

                            print("Status: MALICIOUS\n")

                    # ==========================================
                    # Suspicious Files
                    # ==========================================

                    if suspicious_files:

                        print("\nSUSPICIOUS FILES")
                        print("-" * 40)

                        for item in suspicious_files:

                            file = item["file"]
                            result = item["result"]

                            print(
                                f"File: {file['file_name']}"
                            )

                            print(
                                f"VirusTotal Suspicious Detections: "
                                f"{result['suspicious']}"
                            )

                            print("Status: SUSPICIOUS\n")

                    # ==========================================
                    # Unknown Files
                    # ==========================================

                    if unknown_files:

                        print("\nFILES WITH NO VIRUSTOTAL REPORT")
                        print("-" * 40)

                        for file in unknown_files:

                            print(
                                f"- {file['file_name']}"
                            )

                    # ==========================================
                    # LLM Explanation and Recommendation
                    # ==========================================

                    print("\nAI Explanation")
                    print("-" * 40)

                    ai_response = llm.explain_file_security(
                        username=username,
                        total_files=len(files),
                        malicious_count=len(malicious_files),
                        suspicious_count=len(suspicious_files),
                        unknown_count=len(unknown_files),
                        clean_count=len(clean_files)
                    )

                    # Display the LLM response
                    print(ai_response)
        # ==========================================
        # USER RISK
        # ==========================================

        elif intent == "user_risk":

            username = bot.extract_username(question)
            print("Extracted Username:", username)

            user = db.get_user_risk(username)

            if user is None:

                print("\nUser not found.")

            else:

                print("\nUser Details")
                print("-" * 40)

                print(f"Username              : {user['username']}")
                print(f"Risk Score            : {user['risk_score']}")
                print(f"Threat Level          : {user['threat_level']}")
                print(f"Failed Attempts       : {user['failed_attempts']}")
                print(f"Session Duration      : {user['session_duration']}")
                print(f"Suspicious Activity   : {'Yes' if user['suspicious_activity'] else 'No'}")
                print(f"Blocked               : {'Yes' if user['blocked'] else 'No'}")

                # ----------------------------------
                # Retrieve Relevant Policies (RAG)
                # ----------------------------------

                knowledge = rag.get_policy(user)

                print("\nGenerating AI response...")

                answer = llm.explain_user_risk(
                    user,
                    question,
                    knowledge
                )

                print("AI generation completed.")
                print("\nAI Assistant")
                print("-" * 40)
                print(answer)

        
        
        # ==========================================
        # FUSED DATASET IP SECURITY
        # ==========================================

        elif intent == "fused_ip_security":

            ip_address = bot.extract_ip_address(question)

            if ip_address is None:

                print("\nPlease provide a valid IP address.")

            else:

                print("\nRetrieving fused dataset records...")
                records = rag.get_fused_ip_records(ip_address)

                print("Matching Records:", len(records))

                print("\nGenerating AI response...")

                answer = llm.explain_fused_ip_security(
                    question,
                    records
                )

                print("\nAI Security Assistant")
                print("-" * 40)
                print(answer)

        # ==========================================
        # UNKNOWN
        # ==========================================

        else:

            print("\nI can only answer questions related to SecureShare security.")


        
       