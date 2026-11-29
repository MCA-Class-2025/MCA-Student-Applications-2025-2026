from transformers import pipeline
import re
import json

class LLMEngine:

    def __init__(self):

        self.generator = pipeline(
            "text-generation",
            model="Qwen/Qwen2.5-1.5B-Instruct"
        )


    # ==========================================
    # Explain User Risk
    # ==========================================

    def explain_user_risk(self, user, question, knowledge):

        response = f"🔒 Security Analysis for {user['username']}\n\n"

        response += f"Risk Score: {user['risk_score']}\n"
        response += f"Threat Level: {user['threat_level']}\n"
        response += f"Failed Login Attempts: {user['failed_attempts']}\n"
        response += f"Session Duration: {user['session_duration']} seconds\n"
        response += f"Suspicious Activity: {'Yes' if user['suspicious_activity'] else 'No'}\n"
        response += f"Account Status: {'Blocked' if user['blocked'] else 'Active'}\n\n"

        response += "Explanation\n"

        if user["threat_level"] == "High":

            response += (
                "This user has been classified as High Risk because the security "
                "assessment detected behaviour that may threaten the system. "
                "Immediate administrator attention is recommended.\n\n"
            )

            recommendation = (
                "• Notify the administrator immediately.\n"
                "• Investigate recent login activity.\n"
                "• Review the account before allowing sensitive operations."
            )

        elif user["threat_level"] == "Medium":

            response += (
                "This user has been classified as Medium Risk. While no critical "
                "threat has been detected, additional verification is recommended "
                "to reduce potential security risks.\n\n"
            )

            recommendation = (
                "• Allow login with caution.\n"
                "• Monitor future login activity.\n"
                "• Recommend a password change."
            )

        else:

            response += (
                "This user has been classified as Low Risk. No suspicious "
                "activity or failed login attempts were detected, indicating "
                "normal account behaviour.\n\n"
            )

            recommendation = (
                "• Allow access.\n"
                "• Continue routine monitoring.\n"
                "• No administrator action is required."
            )

        if user["session_duration"] > 1800:

            response += (
                "\nObservation:\n"
                "The session duration is longer than normal. "
                "Although the current risk remains unchanged, "
                "extended sessions should be monitored.\n"
            )

        if user["failed_attempts"] > 0:

            response += (
                "\nObservation:\n"
                "Previous failed login attempts were detected. "
                "This should continue to be monitored.\n"
            )

        if user["suspicious_activity"]:

            response += (
                "\nObservation:\n"
                "Suspicious activity has been recorded for this user.\n"
            )

        response += "\nRecommendation\n"
        response += recommendation

        return response


    # ==========================================
    # Explain Combined File Security Results
    # ==========================================

    def explain_file_security(self, scan_result):

        username = scan_result["username"]

        total_files = scan_result["files_found"]

        malicious_files = scan_result["malicious_files"]

        suspicious_files = scan_result["suspicious_files"]

        unknown_files = scan_result["unknown_files"]

        malicious_count = len(malicious_files)

        suspicious_count = len(suspicious_files)

        unknown_count = len(unknown_files)


        malicious_names = ", ".join(malicious_files)

        suspicious_names = ", ".join(suspicious_files)

        unknown_names = ", ".join(unknown_files)


        # ==========================================
        # Build LLM Prompt
        # ==========================================

        prompt = f"""
You are a cybersecurity assistant.

Analyze this file security scan.

User: {username}
Files scanned: {total_files}

Malicious files: {malicious_count}
Malicious file names: {malicious_names if malicious_names else "None"}

Suspicious files: {suspicious_count}
Suspicious file names: {suspicious_names if suspicious_names else "None"}

Files with no VirusTotal report: {unknown_count}
Unknown file names: {unknown_names if unknown_names else "None"}

Return EXACTLY this format:

EXPLANATION:
[One short paragraph explaining the scan result.]

RECOMMENDATION:
[One short paragraph giving practical cybersecurity actions.]

Rules:
- Keep both sections short.
- Do not merge the explanation and recommendation.
- Do not use bullet points.
- Do not add any other headings.
- Do not invent detections.
- Do not say an unreported file is safe.
- Do not address the user directly.
"""


        try:

            result = self.generator(
                prompt,
                max_new_tokens=80,
                do_sample=False,
                return_full_text=False
            )

            response = result[0]["generated_text"].strip()


            # ==========================================
            # Clean response
            # ==========================================

            response = response.replace(
                "Assistant:",
                ""
            ).strip()


            # ==========================================
            # Extract Explanation
            # ==========================================

            if "EXPLANATION:" in response:

                explanation_part = response.split(
                    "EXPLANATION:",
                    1
                )[1]

            else:

                explanation_part = response


            # ==========================================
            # Extract Recommendation
            # ==========================================

            if "RECOMMENDATION:" in explanation_part:

                explanation, recommendation = (
                    explanation_part.split(
                        "RECOMMENDATION:",
                        1
                    )
                )

                explanation = explanation.strip()

                recommendation = recommendation.strip()

            else:

                explanation = explanation_part.strip()

                recommendation = ""


            # ==========================================
            # Clean accidental headings
            # ==========================================

            explanation = explanation.replace(
                "Explanation:",
                ""
            ).strip()

            recommendation = recommendation.replace(
                "Recommendation:",
                ""
            ).strip()


            # ==========================================
            # Validate result
            # ==========================================

            if explanation and recommendation:

                return {
                    "explanation": explanation,
                    "recommendation": recommendation
                }


        except Exception as e:

            print(
                "LLM file security explanation error:",
                e,
                flush=True
            )


        # ==========================================
        # Safe deterministic fallback
        # ==========================================

        if malicious_count > 0:

            explanation = (
                f"The scan identified {malicious_count} malicious "
                f"file{'s' if malicious_count != 1 else ''}. "
                f"The detection was reported by VirusTotal or "
                f"MalwareBazaar."
            )

            recommendation = (
                "Restrict access to the affected file"
                f"{'s' if malicious_count != 1 else ''}, "
                "quarantine them, and investigate the detected "
                "malware before allowing further access."
            )


        elif suspicious_count > 0:

            explanation = (
                f"The scan identified {suspicious_count} suspicious "
                f"file{'s' if suspicious_count != 1 else ''}. "
                "The files require additional security review."
            )

            recommendation = (
                "Restrict sensitive operations involving the "
                "suspicious files and perform additional analysis "
                "before allowing access."
            )


        elif unknown_count > 0:

            explanation = (
                "No malicious or suspicious detections were "
                "identified in the available scan results, but "
                f"{unknown_count} file"
                f"{'s' if unknown_count != 1 else ''} "
                "could not be fully verified because no VirusTotal "
                "report was available."
            )

            recommendation = (
                "Do not treat unreported files as verified safe. "
                "Continue monitoring them and perform another "
                "security check when additional threat "
                "intelligence becomes available."
            )


        else:

            explanation = (
                "No malicious or suspicious activity was identified "
                "by the available VirusTotal and MalwareBazaar "
                "results."
            )

            recommendation = (
                "No immediate security action is required. "
                "Continue routine monitoring and periodic file "
                "security checks."
            )


        return {
            "explanation": explanation,
            "recommendation": recommendation
        }


    # ==========================================
    # Explain IP Security
    # ==========================================

    def explain_ip_security(
        self,
        question,
        abuse_result,
        ipinfo_result
    ):

        # --------------------------------------
        # Extract AbuseIPDB information
        # --------------------------------------

        ip_address = abuse_result.get(
            "ip_address",
            ipinfo_result.get("ip_address", "Unknown")
        )

        abuse_score = abuse_result.get(
            "abuse_confidence_score",
            "Unknown"
        )

        total_reports = abuse_result.get(
            "total_reports",
            "Unknown"
        )

        usage_type = abuse_result.get(
            "usage_type",
            "Unknown"
        )

        isp = abuse_result.get(
            "isp",
            "Unknown"
        )

        domain = abuse_result.get(
            "domain",
            "Unknown"
        )

        # --------------------------------------
        # Extract IPinfo information
        # --------------------------------------

        city = ipinfo_result.get(
            "city",
            "Unknown"
        )

        region = ipinfo_result.get(
            "region",
            "Unknown"
        )

        country = ipinfo_result.get(
            "country",
            "Unknown"
        )

        location = ipinfo_result.get(
            "location",
            "Unknown"
        )

        organization = ipinfo_result.get(
            "organization",
            "Unknown"
        )

        timezone = ipinfo_result.get(
            "timezone",
            "Unknown"
        )

        # ======================================
        # Build LLM prompt
        # ======================================

        prompt = f"""
You are a cybersecurity assistant.

Generate a short IP security report using ONLY the information
provided below.

User Question:
{question}

IP Address:
{ip_address}

ABUSEIPDB:
Abuse Confidence Score: {abuse_score}
Total Reports: {total_reports}
Country Code: {abuse_result.get("country_code", "Unknown")}
Usage Type: {usage_type}
ISP: {isp}
Domain: {domain}

IPINFO:
City: {city}
Region: {region}
Country: {country}
Location: {location}
Organization: {organization}
Timezone: {timezone}

Return EXACTLY these four sections:

Explanation:
[One short paragraph explaining the security meaning of the
available AbuseIPDB results and relevant IPinfo information.]

Recommendation:
[One short paragraph giving a practical security recommendation.]

Rules:
- Keep the explanation to 2 sentences maximum.
- Keep the recommendation to 1 or 2 sentences maximum.
- Do not merge Explanation and Recommendation.
- Do not invent any security findings.
- Do not call the IP malicious unless the provided AbuseIPDB
  information supports that conclusion.
- An Abuse Confidence Score of 0 and Total Reports of 0 means
  there are no reported abuses in the provided AbuseIPDB data.
- Use IPinfo for location and network information.
- Do not treat location or organization information as evidence
  of malicious activity.
- Do not mention information that is not provided.
"""

        try:

            result = self.generator(
                prompt,
                max_new_tokens=120,
                do_sample=False,
                return_full_text=False
            )

            response = result[0][
                "generated_text"
            ].strip()

            response = response.replace(
                "Assistant:",
                ""
            ).strip()

            # ----------------------------------
            # Extract Explanation
            # ----------------------------------

            if "Explanation:" in response:

                explanation = response.split(
                    "Explanation:",
                    1
                )[1]

            else:

                explanation = response

            # ----------------------------------
            # Extract Recommendation
            # ----------------------------------

            if "Recommendation:" in explanation:

                explanation, recommendation = (
                    explanation.split(
                        "Recommendation:",
                        1
                    )
                )

            else:

                recommendation = ""

            explanation = explanation.strip()
            recommendation = recommendation.strip()

            # ----------------------------------
            # Remove accidental extra headings
            # ----------------------------------

            explanation = explanation.replace(
                "EXPLANATION:",
                ""
            ).strip()

            recommendation = recommendation.replace(
                "RECOMMENDATION:",
                ""
            ).strip()

            # ----------------------------------
            # If LLM produced both sections,
            # return structured response
            # ----------------------------------

            if explanation and recommendation:

                return (
                    "IP SECURITY REPORT\n\n"

                    f"IP Address: {ip_address}\n\n"

                    "Location\n"
                    f"City: {city}\n"
                    f"Region: {region}\n"
                    f"Country: {country}\n\n"

                    "Network\n"
                    f"ISP: {isp}\n"
                    f"Organization: {organization}\n"
                    f"Usage Type: {usage_type}\n\n"

                    "AbuseIPDB\n"
                    f"Abuse Confidence Score: {abuse_score}\n"
                    f"Total Reports: {total_reports}\n\n"

                    "Explanation\n"
                    f"{explanation}\n\n"

                    "Recommendation\n"
                    f"{recommendation}"
                )

        except Exception as e:

            print(
                "LLM IP security error:",
                e,
                flush=True
            )

        # ======================================
        # Deterministic fallback
        # ======================================

        if str(abuse_score) == "0" and str(total_reports) == "0":

            explanation = (
                "The IP address has no reported abuse in the "
                "available AbuseIPDB results. IPinfo identifies "
                f"the address as {organization} in {city}, {country}."
            )

            recommendation = (
                "No immediate action is required based on the "
                "available results. Continue routine monitoring "
                "of the IP address."
            )

        else:

            explanation = (
                f"The IP address has an AbuseIPDB confidence "
                f"score of {abuse_score} with {total_reports} "
                "reported incidents in the available results."
            )

            recommendation = (
                "Review the reported activity and consider "
                "additional investigation before allowing "
                "sensitive activity from this IP."
            )

        return (
            "IP SECURITY REPORT\n\n"

            f"IP Address: {ip_address}\n\n"

            "Location\n"
            f"City: {city}\n"
            f"Region: {region}\n"
            f"Country: {country}\n\n"

            "Network\n"
            f"ISP: {isp}\n"
            f"Organization: {organization}\n"
            f"Usage Type: {usage_type}\n\n"

            "AbuseIPDB\n"
            f"Abuse Confidence Score: {abuse_score}\n"
            f"Total Reports: {total_reports}\n\n"

            "Explanation\n"
            f"{explanation}\n\n"

            "Recommendation\n"
            f"{recommendation}"
        )
    
    # ==========================================
    # NEW: Explain Fused Dataset IP Security
    # ==========================================

    def explain_fused_ip_security(self, question, records):

        if not records:
            return (
                "FUSED DATASET SECURITY REPORT\n\n"
                "No matching IP address records were found "
                "in the fused dataset."
            )

        # --------------------------------------
        # Retrieve matching dataset information
        # --------------------------------------

        total_records = len(records)
        record = records[0]

        def display(value):
            if value is None or value == "":
                return "Not Available"

            if isinstance(value, bool):
                return "Yes" if value else "No"

            return str(value)

        ip_address = display(record.get("ip_address"))
        failed_attempts = display(record.get("failed_attempts"))
        success = display(record.get("success"))
        account_status = display(record.get("account_status"))
        suspicious_activity = display(
            record.get("suspicious_activity")
        )
        blocked = display(record.get("blocked"))

        abuse_score = display(
            record.get("AbuseIPDB Abuse Confidence Score")
        )
        total_reports = display(
            record.get("AbuseIPDB Total Reports")
        )
        abuse_country = display(
            record.get("AbuseIPDB Country Code")
        )
        usage_type = display(
            record.get("AbuseIPDB Usage Type")
        )
        isp = display(record.get("AbuseIPDB ISP"))

        city = display(record.get("IPinfo City"))
        region = display(record.get("IPinfo Region"))
        country = display(record.get("IPinfo Country"))
        organization = display(
            record.get("IPinfo Organization")
        )
        location = display(record.get("IPinfo Location"))

        # --------------------------------------
        # Build LLM prompt
        # --------------------------------------

        prompt = f"""
You are SecureShare's cybersecurity assistant.

Answer this question using only the dataset information.

Question: {question}

IP Address: {ip_address}

Authentication Information:
Failed Attempts: {failed_attempts}
Login Success Flag: {success}
Account Status: {account_status}
Suspicious Activity: {suspicious_activity}
Blocked Status: {blocked}

AbuseIPDB Information:
Abuse Confidence Score: {abuse_score}
Total Reports: {total_reports}
Country Code: {abuse_country}
Usage Type: {usage_type}
ISP: {isp}

IPinfo Information:
City: {city}
Region: {region}
Country: {country}
Organization: {organization}
Location: {location}

Write ONLY these two sections:

1. Combined Security Assessment:
Write 1–2 concise sentences combining the
authentication and API findings.

2. Recommendation:
Write 1–2 concise, actionable sentences.

Rules:
- Make the recommendation specific to the authentication records and API intelligence.
- Always provide a complete recommendation.
- Do not stop mid-sentence.
- Do not repeat the explanation.
- Keep the recommendation concise and practical.
- Do not claim that an IP address is completely safe just because no abuse reports are found.
"""

        # --------------------------------------
        # Generate LLM recommendation
        # --------------------------------------

        generated_assessment = ""
        recommendation = ""

        try:

            result = self.generator(
                prompt,
                max_new_tokens=200,
                do_sample=False,
                return_full_text=False
            )

            generated_assessment = (
                result[0]["generated_text"].strip()
            )

            generated_assessment = (
                generated_assessment.replace(
                    "Assistant:", ""
                ).strip()
            )

            if (
                "Combined Security Assessment:" in generated_assessment
                and "Recommendation:" in generated_assessment
            ):

                generated_assessment = (
                    generated_assessment.split(
                        "Combined Security Assessment:", 1
                    )[1]
                )

                assessment, recommendation = (
                    generated_assessment.split(
                        "Recommendation:", 1
                    )
                )

                generated_assessment = assessment.strip()
                recommendation = recommendation.strip()

        except Exception as e:

            print(
                "Fused dataset LLM explanation error:",
                e,
                flush=True
            )

        # --------------------------------------
        # Safe fallback if LLM output is incomplete
        # --------------------------------------

        if not generated_assessment or not recommendation:

            generated_assessment = (
                f"The record reports {failed_attempts} failed "
                f"attempts, a login success flag of {success}, "
                f"account status {account_status}, suspicious "
                f"activity: {suspicious_activity}, and blocked "
                f"status: {blocked}. AbuseIPDB reports an abuse "
                f"confidence score of {abuse_score} and "
                f"{total_reports} total reports."
            )

            recommendation = (
                "Review the authentication history and account "
                "status, and continue monitoring the IP address. "
                "Do not consider a zero abuse score a guarantee "
                "that the IP address is safe."
            )

        # --------------------------------------
        # Final Fused Dataset Security Report
        # --------------------------------------

        return (
            "FUSED DATASET SECURITY REPORT\n\n"

            f"IP Address: {ip_address}\n"
            f"Matching Records: {total_records}\n"
            "Showing details from the first matching record.\n\n"

            "1. AUTHENTICATION ANALYSIS\n"
            f"Failed Attempts: {failed_attempts}\n"
            f"Login Success Flag: {success}\n"
            f"Account Status: {account_status}\n"
            f"Suspicious Activity: {suspicious_activity}\n"
            f"Blocked Status: {blocked}\n\n"

            "2. API INTELLIGENCE\n"
            f"Abuse Confidence Score: {abuse_score}\n"
            f"Total Abuse Reports: {total_reports}\n"
            f"Country Code: {abuse_country}\n"
            f"Usage Type: {usage_type}\n"
            f"ISP: {isp}\n"
            f"City: {city}\n"
            f"Region: {region}\n"
            f"Country: {country}\n"
            f"Organization: {organization}\n"
            f"Location: {location}\n\n"

            "3. COMBINED SECURITY ASSESSMENT\n"
            f"{generated_assessment}\n\n"

            "4. RECOMMENDATION\n"
            f"{recommendation}"
        )

