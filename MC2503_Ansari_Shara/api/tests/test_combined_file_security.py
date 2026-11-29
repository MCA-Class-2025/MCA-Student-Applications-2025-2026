from file_security_scanner import FileSecurityScanner


print("=" * 60)
print("SECURESHARE COMBINED FILE SECURITY SCANNER")
print("=" * 60)


username = input("\nEnter username: ").strip()


scanner = FileSecurityScanner()


print(f"\nScanning files belonging to: {username}\n")


result = scanner.scan_user_files(username)


print("=" * 60)
print("SECURITY SUMMARY")
print("=" * 60)


print(f"\nUser: {result['username']}")
print(f"Files Found: {result['files_found']}")
print(f"Files Scanned: {result['files_scanned']}")


# ==========================================
# Individual results
# ==========================================

for item in result["results"]:

    print("\n" + "-" * 60)

    print(f"File: {item['file_name']}")

    if item.get("sha256"):
        print(f"SHA-256: {item['sha256']}")

    print(f"Status: {item['status']}")


# ==========================================
# Malicious
# ==========================================

print("\n" + "=" * 60)
print("MALICIOUS FILES")
print("=" * 60)

if result["malicious_files"]:

    for file_name in result["malicious_files"]:
        print(f"- {file_name}")

else:

    print("None")


# ==========================================
# Suspicious
# ==========================================

print("\n" + "=" * 60)
print("SUSPICIOUS FILES")
print("=" * 60)

if result["suspicious_files"]:

    for file_name in result["suspicious_files"]:
        print(f"- {file_name}")

else:

    print("None")


# ==========================================
# Unknown
# ==========================================

print("\n" + "=" * 60)
print("FILES WITHOUT VIRUSTOTAL REPORT")
print("=" * 60)

if result["unknown_files"]:

    for file_name in result["unknown_files"]:
        print(f"- {file_name}")

else:

    print("None")


# ==========================================
# Overall status
# ==========================================

print("\n" + "=" * 60)
print("OVERALL SECURITY STATUS")
print("=" * 60)


if result["malicious_files"]:

    print("MALICIOUS FILES DETECTED")

elif result["suspicious_files"]:

    print("SUSPICIOUS FILES DETECTED")

elif result["unknown_files"]:

    print("NO KNOWN MALWARE DETECTED, BUT SOME FILES ARE UNVERIFIED")

else:

    print("NO KNOWN THREAT DETECTED")


print("\n" + "=" * 60)
print("SCAN COMPLETE")
print("=" * 60)