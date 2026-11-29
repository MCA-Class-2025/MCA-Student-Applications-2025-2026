import os

from flask import Flask, request, jsonify

from database import Database
from rag_engine import RAGEngine
from llm_engine import LLMEngine
from chatbot import ChatBot
from virus_total import VirusTotal
from url_scanner import URLScanner
from file_security_scanner import FileSecurityScanner
from nvd_api import NVD
from mitre_attack import MITREAttack
from abuse_ipdb import AbuseIPDB
from ipinfo_api import IPInfo


app = Flask(__name__)

print("Loading AI Security Assistant...")

bot = ChatBot()
db = Database()
rag = RAGEngine()
llm = LLMEngine()
vt = VirusTotal()
urlhaus_key = os.getenv("URLHAUS_AUTH_KEY")

if not urlhaus_key:
    raise ValueError("URLHAUS_AUTH_KEY not found in .env")

url_scanner = URLScanner(urlhaus_key)

file_scanner = FileSecurityScanner()

# -----------------------------------------
# NVD
# -----------------------------------------

nvd = NVD()

# -----------------------------------------
# MITRE ATT&CK
# -----------------------------------------

mitre = MITREAttack()
# -----------------------------------------
# AbuseIPDB
# -----------------------------------------

abuse_ipdb = AbuseIPDB()

# -----------------------------------------
# IPinfo
# -----------------------------------------

ipinfo = IPInfo()

print("AI Assistant Ready!")


@app.route("/chat", methods=["POST"])
def chat():

    print("========== NEW REQUEST ==========", flush=True)

    data = request.get_json()
    print("DATA:", data, flush=True)

    question = data.get("question", "").strip()
    print("QUESTION:", question, flush=True)

    if question == "":
        return jsonify({
            "status": "error",
            "message": "Question cannot be empty."
        })

    intent = bot.detect_intent(question)
    print("INTENT:", intent, flush=True)

    # -----------------------------------------
    # USER RISK
    # -----------------------------------------

    if intent == "user_risk":

        username = bot.extract_username(question)

        user = db.get_user_risk(username)

        if user is None:

            return jsonify({
                "status": "error",
                "message": "User not found."
            })

        knowledge = rag.get_policy(user)

        answer = llm.explain_user_risk(
            user,
            question,
            knowledge
        )

        return jsonify({

            "status": "success",

            "raw": {

                "Username": user["username"],
                "Risk Score": user["risk_score"],
                "Threat Level": user["threat_level"],
                "Failed Attempts": user["failed_attempts"],
                "Session Duration": user["session_duration"],
                "Suspicious Activity": "Yes" if user["suspicious_activity"] else "No",
                "Blocked": "Yes" if user["blocked"] else "No"

            },

            "answer": answer

        })


    # -----------------------------------------
    # HIGH RISK USERS
    # -----------------------------------------

    elif intent == "high_risk_users":

        users = db.get_high_risk_users()

        answer = ""

        for u in users:

            answer += (
                f"👤 {u['username']}\n"
                f"Risk Score: {u['risk_score']}\n"
                f"Threat Level: {u['threat_level']}\n\n"

                "Explanation\n"
                "This user is classified as High Risk because of the high risk score and requires immediate administrator attention.\n\n"

                "Recommendation\n"
                "• Verify the user's identity.\n"
                "• Notify the administrator.\n"
                "• Restrict access until the account is reviewed.\n\n"
            )

        return jsonify({
            "status": "success",
            "answer": answer
        })


    # -----------------------------------------
    # MEDIUM RISK USERS
    # -----------------------------------------

    elif intent == "medium_risk_users":

        users = db.get_medium_risk_users()

        return jsonify({

            "status": "success",

            "answer": "\n\n".join(

                [
                    f"👤 {u['username']}\n"
                    f"Risk Score: {u['risk_score']}\n"
                    f"Threat Level: {u['threat_level']}\n\n"
                    
                    "Explanation\n"
                    "The user should be monitored closely.\n\n"
                    
                    "Recommendation\n"
                    "Continue monitoring, recommend password change.\n\n"
                ]

            )

        })


    # -----------------------------------------
    # LOW RISK USERS
    # -----------------------------------------

    elif intent == "low_risk_users":

        users = db.get_low_risk_users()

        return jsonify({

            "status": "success",

            "answer": "\n\n".join(

                [
                    f"👤 {u['username']}\n"
                    f"Risk Score: {u['risk_score']}\n"
                    f"Threat Level: {u['threat_level']}\n\n"
                                        
                    "Explanation\n"
                    "No suspicious activity detected.\n\n"
                                        
                    "Recommendation\n"
                    "Allow access and continue routine monitoring.\n\n"
                ]

            )

        })


    # -----------------------------------------
    # BOCKED USERS
    # -----------------------------------------

    elif intent == "blocked_users":

        users = db.get_blocked_users()

        if not users:

            return jsonify({
                "status": "success",
                "answer": "No Blocked users found."
            })

        answer = "🚫 Blocked Users\n\n"

        for u in users:

            answer += (
                f"👤 {u['username']}\n"
                f"Risk Score: {u['risk_score']}\n"
                f"Threat Level: {u['threat_level']}\n\n"
                                                        
                "Explanation\n"
                "The account has been blocked due to security policy"
                                                        
                "Recommendation\n"
                "Keep the account blocked until verified."
            )

        return jsonify({
            "status": "success",
            "answer": answer
        })


    # -----------------------------------------
    # FAILED LOGINS
    # -----------------------------------------

    elif intent == "failed_logins":

        users = db.get_failed_logins()

        return jsonify({

            "status": "success",

            "answer": "\n".join(

                [
                    f"{u['username']} - {u['failed_attempts']} failed login attempts"
                    for u in users
                ]

            )

        })


    # -----------------------------------------
    # RISK SUMMARY
    # -----------------------------------------

    elif intent == "risk_summary":

        s = db.get_risk_summary()[0]

        return jsonify({

            "status": "success",

            "answer":
            f"""📊 Risk Summary

            Total Users: {s['total_users']}

            High Risk: {s['high_risk']}

            Medium Risk: {s['medium_risk']}

            Low Risk: {s['low_risk']}"""

        })

        # -----------------------------------------
    # FILE SECURITY
    # -----------------------------------------

    elif intent == "file_security":

        username = bot.extract_file_username(question)

        if username is None:

            return jsonify({
                "status": "error",
                "message": "Please specify a username."
            })


        # ==========================================
        # Combined VirusTotal + MalwareBazaar Scan
        # ==========================================

        scan_result = file_scanner.scan_user_files(username)


        if scan_result["files_found"] == 0:

            return jsonify({
                "status": "success",
                "answer": f"No files found for user: {username}"
            })


        # ==========================================
        # Build Combined File Security Report
        # ==========================================

        answer = "FILE SECURITY REPORT\n\n"

        answer += f"User: {username}\n"
        answer += f"Files Scanned: {scan_result['files_scanned']}\n\n"

        answer += "OVERALL RESULT\n\n"

        answer += (
            f"Malicious: {len(scan_result['malicious_files'])}\n"
            f"Suspicious: {len(scan_result['suspicious_files'])}\n"
            f"Unknown: {len(scan_result['unknown_files'])}\n"
        )

        answer += "\nFILE RESULTS\n\n"


        # ==========================================
        # Individual File Results
        # ==========================================

        for result in scan_result["results"]:

            file_name = result["file_name"]
            status = result["status"]

            vt = result.get("virustotal", {})
            mb = result.get("malwarebazaar", {})

            vt_found = vt.get("found", False)
            vt_malicious = vt.get("malicious", 0)
            vt_suspicious = vt.get("suspicious", 0)

            mb_malicious = mb.get("malicious", False)

            answer += f"{file_name}\n"
            answer += f"Status: {status}\n"

            # VirusTotal result
            if vt_found:

                answer += (
                    f"VirusTotal: "
                    f"{vt_malicious} malicious, "
                    f"{vt_suspicious} suspicious\n"
                )

            else:

                answer += "VirusTotal: No report\n"

            # MalwareBazaar result
            if mb_malicious:

                answer += "MalwareBazaar: MALICIOUS\n"

            else:

                answer += "MalwareBazaar: Not listed\n"

            answer += "\n"


        # ==========================================
        # LLM Explanation + Recommendation
        # ==========================================
        print("========== STARTING FILE SECURITY LLM ==========", flush=True)

        ai_response = llm.explain_file_security(
            scan_result
        )

        print("========== FILE SECURITY LLM FINISHED ==========", flush=True)

        answer += "\nExplanation\n\n"

        answer += ai_response["explanation"]

        answer += "\n\nRecommendation\n\n"

        answer += ai_response["recommendation"]


        # ==========================================
        # Return VirusTotal Response
        # ==========================================

        return jsonify({

            "status": "success",

            "answer": answer,

            "scan": scan_result

        })


    # -----------------------------------------
    # URL SECURITY - URLHAUS
    # -----------------------------------------

    elif intent == "url_security":

        username = bot.extract_file_username(question)

        if username is None:

            return jsonify({
                "status": "error",
                "message": "Please specify a username."
            })

        files = db.get_user_files(username)

        if not files:

            return jsonify({
                "status": "success",
                "answer": f"No files found for user: {username}"
            })

        # -----------------------------------------
        # Scan files using URLhaus
        # -----------------------------------------

        results = url_scanner.scan_files(files)

        summary = url_scanner.create_summary(results)

        # -----------------------------------------
        # Build Response
        # -----------------------------------------

        answer = "URL Security Report\n\n"

        answer += f"User: {username}\n"
        answer += f"Files Scanned: {summary['total_files']}\n"
        answer += f"Files Containing URLs: {summary['files_with_urls']}\n"
        answer += f"Total URLs Found: {summary['total_urls']}\n"
        answer += f"Malicious URLs: {summary['malicious_urls']}\n"
        answer += f"URLs Not Found in URLhaus: {summary['not_found_urls']}\n"
        answer += f"URLhaus Errors: {summary['error_urls']}\n"


        # -----------------------------------------
        # Malicious URLs
        # -----------------------------------------

        if summary["malicious_details"]:

            answer += "\nMALICIOUS URLs\n\n"

            for item in summary["malicious_details"]:

                answer += (
                    f"- File: {item['file_name']}\n"
                    f"  URL: {item['url']}\n"
                    f"  Status: {item['status']}\n"
                    f"  Threat: {item['threat']}\n"
                    f"  Host: {item['host']}\n"
                )

        else:

            answer += (
                "\nNo URLhaus-listed malicious URLs "
                "were found in the user's files.\n"
            )


        # -----------------------------------------
        # Explanation
        # -----------------------------------------

        answer += "\nExplanation\n\n"

        if summary["malicious_urls"] > 0:

            answer += (
                "One or more URLs found in the user's files "
                "are listed as malicious by URLhaus. "
                "These URLs should be treated as security risks "
                "and should not be accessed."
            )

        elif summary["error_urls"] > 0:

            answer += (
                "No malicious URLs were identified from the "
                "successful URLhaus checks, but some URL checks "
                "could not be completed because of API errors."
            )

        elif summary["total_urls"] > 0:

            answer += (
                "The URLs found in the user's files were checked "
                "against URLhaus. No URLhaus-listed malicious URLs "
                "were detected."
            )

        else:

            answer += (
                "No URLs were found in the user's files, so there "
                "were no URLs to check against URLhaus."
            )


        # -----------------------------------------
        # Recommendation
        # -----------------------------------------

        answer += "\n\nRecommendation\n\n"

        if summary["malicious_urls"] > 0:

            answer += (
                "Do not access the malicious URLs. "
                "Review the affected files and restrict access "
                "until they have been verified."
            )

        elif summary["error_urls"] > 0:

            answer += (
                "Review the URLs for which the security check "
                "failed and perform another scan when the "
                "URLhaus service is available."
            )

        else:

            answer += (
                "No additional action is required based on the "
                "available URLhaus results. Continue routine "
                "security monitoring."
            )


        return jsonify({

            "status": "success",

            "answer": answer

        })

    # -----------------------------------------
    # IP SECURITY - ABUSEIPDB + IPINFO
    # -----------------------------------------

    elif intent == "ip_security":

        ip_address = bot.extract_ip_address(
            question
        )

        if ip_address is None:

            return jsonify({
                "status": "error",
                "message": "Please provide a valid IP address."
            })

        print(
            "IP ADDRESS:",
            ip_address,
            flush=True
        )

        # -----------------------------------------
        # AbuseIPDB
        # -----------------------------------------

        print(
            "Checking AbuseIPDB...",
            flush=True
        )

        abuse_result = abuse_ipdb.check_ip(
            ip_address
        )

        # -----------------------------------------
        # IPinfo
        # -----------------------------------------

        print(
            "Checking IPinfo...",
            flush=True
        )

        ipinfo_result = ipinfo.lookup_ip(
            ip_address
        )

        # -----------------------------------------
        # Check API errors
        # -----------------------------------------

        if "error" in abuse_result:

            return jsonify({
                "status": "error",
                "message": (
                    "Unable to retrieve AbuseIPDB "
                    "information."
                )
            })

        if "error" in ipinfo_result:

            return jsonify({
                "status": "error",
                "message": (
                    "Unable to retrieve IPinfo "
                    "information."
                )
            })

        # -----------------------------------------
        # Generate LLM response
        # -----------------------------------------

        print(
            "Generating IP security explanation...",
            flush=True
        )

        ai_response = llm.explain_ip_security(
            question=question,
            abuse_result=abuse_result,
            ipinfo_result=ipinfo_result
        )

        print(
            "IP security analysis completed.",
            flush=True
        )

        # -----------------------------------------
        # Return response
        # -----------------------------------------

        return jsonify({

            "status": "success",

            "answer": ai_response,

            "ip_address": ip_address,

            "api_data": {

                "AbuseIPDB": abuse_result,

                "IPinfo": ipinfo_result

            }

        })

    # -----------------------------------------
    # VULNERABILITY SEARCH - NVD
    # -----------------------------------------

    elif intent == "vulnerability_search":

        keyword = question.strip()

        remove_phrases = [
            "what vulnerabilities are associated with",
            "what vulnerabilities are related to",
            "what vulnerabilities affect",
            "show me vulnerabilities for",
            "show vulnerabilities for",
            "find vulnerabilities for",
            "search vulnerabilities for",
            "what are the vulnerabilities in",
            "what are the vulnerabilities for",
            "vulnerabilities in",
            "vulnerabilities for"
        ]

        keyword_lower = keyword.lower()

        for phrase in remove_phrases:

            if keyword_lower.startswith(phrase):
                keyword = keyword[len(phrase):].strip()
                break

        keyword = keyword.rstrip("?").strip()

        if not keyword:
            return jsonify({
                "status": "error",
                "message": "Please specify a product, software, or technology."
            })

        # Search NVD
        result = nvd.search_cve(keyword)

        if "error" in result:
            return jsonify({
                "status": "error",
                "message": "Unable to retrieve vulnerability information from NVD."
            })

        vulnerabilities = result.get("vulnerabilities", [])
        total_results = result.get("totalResults", 0)

        # -----------------------------------------
        # Build compact report
        # -----------------------------------------

        answer = "NVD Vulnerability Report\n\n"

        answer += f"Software / Technology: {keyword}\n"
        answer += f"Matching CVEs: {total_results}\n\n"

        if not vulnerabilities:

            answer += "No matching vulnerabilities were found in NVD."

        else:

            answer += "Top Matching Vulnerabilities\n\n"

            for item in vulnerabilities[:3]:

                cve = item.get("cve", {})

                cve_id = cve.get("id", "Unknown")

                descriptions = cve.get("descriptions", [])

                description = (
                    descriptions[0].get("value", "")
                    if descriptions
                    else "No description available."
                )

                # Keep description short
                if len(description) > 250:
                    description = description[:250] + "..."

                answer += (
                    f"{cve_id}\n"
                    f"{description}\n\n"
                )

            answer += (
                "Explanation\n\n"
                f"NVD contains {total_results} matching vulnerability "
                f"records for '{keyword}'. The three records above "
                "are shown as a quick security overview."
            )

            answer += (
                "\n\nRecommendation\n\n"
                "Review the listed CVEs and verify whether the affected "
                "software versions are used in the environment. "
                "Apply available security updates where applicable."
            )

        return jsonify({
            "status": "success",
            "answer": answer
        })

    # -----------------------------------------
    # MITRE ATT&CK TECHNIQUE SEARCH
    # -----------------------------------------

    elif intent == "attack_technique":

        import re

        # -----------------------------------------
        # Check for Technique ID
        # -----------------------------------------

        match = re.search(
            r"\bT\d{4}(?:\.\d{3})?\b",
            question.upper()
        )

        technique = None

        if match:

            technique_id = match.group(0)

            technique = mitre.get_technique_by_id(
                technique_id
            )

        # -----------------------------------------
        # Specific Technique
        # -----------------------------------------

        if technique:

            description = technique.get(
                "description",
                ""
            )

            # Remove excessive whitespace
            description = " ".join(
                description.split()
            )

            # Keep answer compact
            if len(description) > 450:
                description = description[:450] + "..."

            answer = (
                "MITRE ATT&CK Technique\n\n"
                f"Technique ID: {technique['id']}\n"
                f"Name: {technique['name']}\n\n"
                "Description\n\n"
                f"{description}\n\n"
                "Explanation\n\n"
                "This technique represents a behavior that "
                "can be used by adversaries during an attack.\n\n"
                "Recommendation\n\n"
                "Review this technique when assessing suspicious "
                "activity and compare observed behavior with the "
                "MITRE ATT&CK knowledge base."
            )

            return jsonify({
                "status": "success",
                "answer": answer
            })

        # -----------------------------------------
        # Keyword Search
        # -----------------------------------------

        search_keyword = question

        remove_phrases = [
            "what is",
            "tell me about",
            "explain",
            "explain the",
            "show me",
            "what does",
            "what are"
        ]

        search_lower = search_keyword.lower()

        for phrase in remove_phrases:

            if search_lower.startswith(phrase):

                search_keyword = search_keyword[
                    len(phrase):
                ].strip()

                break

        search_keyword = search_keyword.rstrip("?").strip()

        results = mitre.search_technique(
            search_keyword
        )

        answer = "MITRE ATT&CK Search\n\n"

        answer += (
            f"Search: {search_keyword}\n"
            f"Matching Techniques: {len(results)}\n\n"
        )

        if not results:

            answer += (
                "No matching MITRE ATT&CK techniques were found."
            )

        else:

            answer += "Top Matching Techniques\n\n"

            for technique in results[:3]:

                description = technique.get(
                    "description",
                    ""
                )

                description = " ".join(
                    description.split()
                )

                if len(description) > 200:
                    description = description[:200] + "..."

                answer += (
                    f"{technique['id']} — "
                    f"{technique['name']}\n"
                    f"{description}\n\n"
                )

            answer += (
                "Explanation\n\n"
                "MITRE ATT&CK provides a structured knowledge base "
                "of adversary tactics and techniques used to describe "
                "common attack behaviors."
            )

        return jsonify({
            "status": "success",
            "answer": answer
        })
    
    # -----------------------------------------
    # FUSED DATASET IP SECURITY
    # -----------------------------------------

    elif intent == "fused_ip_security":

        ip_address = bot.extract_ip_address(question)

        if ip_address is None:

            return jsonify({
                "status": "error",
                "message": "Please provide a valid IP address."
            })

        print(
            "Retrieving fused dataset records...",
            flush=True
        )

        records = rag.get_fused_ip_records(ip_address)

        print(
            "Matching Records:",
            len(records),
            flush=True
        )

        print(
            "Generating fused dataset security report...",
            flush=True
        )

        answer = llm.explain_fused_ip_security(
            question,
            records
        )

        return jsonify({

            "status": "success",

            "answer": answer,

            "ip_address": ip_address,

            "matching_records": len(records)

        })


    # -----------------------------------------
    # UNKNOWN
    # -----------------------------------------

    else:

        return jsonify({

            "status": "error",

            "message": "Unsupported question."

        })
# =========================================
# Start Flask Server
# =========================================

if __name__ == "__main__":

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=False
    )