<?php

session_start();

if(!isset($_SESSION['user_id']))
{
    header("Location: ../auth/login.php");
    exit();
}

require_once("../config/db.php");
require_once("../includes/activity_logger.php");
require_once("../includes/risk_assessment.php");

$user_id = $_SESSION['user_id'];

$file_id = (int)$_GET['id'];

$sql = "SELECT * FROM files WHERE file_id='$file_id'";
$result = mysqli_query($conn,$sql);

if(mysqli_num_rows($result)==0)
{
    die("File not found.");
}

$file = mysqli_fetch_assoc($result);

/* ===========================================
   GET USER SECURITY INFORMATION
=========================================== */

$security = mysqli_fetch_assoc(mysqli_query(
$conn,
"SELECT * FROM user_security WHERE user_id='$user_id'"
));

$failed_attempts = $security['failed_attempts'];

/* ===========================================
   GET USER PRIVILEGE
=========================================== */

$user = mysqli_fetch_assoc(mysqli_query(
$conn,
"SELECT privilege_level FROM users WHERE user_id='$user_id'"
));

$privilege_level = $user['privilege_level'];

/* ===========================================
   READ HISTORICAL DATASET
=========================================== */

$dataset = mysqli_fetch_assoc(mysqli_query(
$conn,
"
SELECT
AVG(session_duration) AS session_duration,
AVG(suspicious_activity) AS suspicious_activity,
AVG(blocked) AS blocked
FROM cybersecurity_dataset
WHERE failed_attempts='$failed_attempts'
"
));

$session_duration = round($dataset['session_duration']);
$suspicious_activity = round($dataset['suspicious_activity']);
$blocked = round($dataset['blocked']);

/* ===========================================
   RESPONSIBLE AI RISK ASSESSMENT
=========================================== */

$risk = calculateRisk(
    $failed_attempts,
    $suspicious_activity,
    $privilege_level,
    $session_duration,
    $blocked
);

$risk_score = $risk['risk_score'];
$threat_level = $risk['threat_level'];
$decision = $risk['decision'];

/* ===========================================
   SAVE RISK ASSESSMENT
=========================================== */

mysqli_query($conn,"
INSERT INTO risk_assessment
(
user_id,
failed_attempts,
suspicious_activity,
threat_level,
risk_score,
decision,
privilege_level,
session_duration,
blocked
)
VALUES
(
'$user_id',
'$failed_attempts',
'$suspicious_activity',
'$threat_level',
'$risk_score',
'$decision',
'$privilege_level',
'$session_duration',
'$blocked'
)
");

/* ===========================================
   ZERO TRUST POLICY
=========================================== */

if($decision=="Deny")
{
    die("Download denied because the user is classified as High Risk.");
}

/* ===========================================
   DOWNLOAD FILE
=========================================== */

$file_path = "../".$file['file_path'];

if(file_exists($file_path))
{
    header('Content-Description: File Transfer');
    header('Content-Type: application/octet-stream');
    header('Content-Disposition: attachment; filename="'.basename($file_path).'"');
    header('Content-Length: '.filesize($file_path));

    logActivity(
        $conn,
        $user_id,
        "Downloaded file: ".$file['file_name'],
        $risk_score,
        $decision
    );

    readfile($file_path);
    exit();
}
else
{
    echo "File does not exist.";
}

?>