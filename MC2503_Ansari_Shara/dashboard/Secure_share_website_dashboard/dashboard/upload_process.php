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

$file_title = trim($_POST['file_title']);
$classification = $_POST['classification'];

if(!isset($_FILES['uploaded_file']))
{
    die("No file selected.");
}

$file = $_FILES['uploaded_file'];

$file_name = $file['name'];
$file_tmp = $file['tmp_name'];
$file_size = $file['size'];

$file_extension = strtolower(pathinfo($file_name, PATHINFO_EXTENSION));

$allowed_extensions = array(
    "pdf",
    "doc",
    "docx",
    "txt",
    "ppt",
    "pptx",
    "xls",
    "xlsx",
    "jpg",
    "jpeg",
    "png"
);

if(!in_array($file_extension, $allowed_extensions))
{
    die("Invalid file type.");
}

if($file_size > 10 * 1024 * 1024)
{
    die("File size must be less than 10MB.");
}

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
    die("Upload denied because the user is classified as High Risk.");
}

/* ===========================================
   FILE UPLOAD
=========================================== */

$new_file_name =
time()."_".basename($file_name);

$target_path =
"uploads/".$new_file_name;

if(move_uploaded_file($file_tmp,"../".$target_path))
{

$sql = "INSERT INTO files
(user_id,file_name,file_path,file_type,classification)
VALUES
(
'$user_id',
'$file_title',
'$target_path',
'$file_extension',
'$classification'
)";

if(mysqli_query($conn,$sql))
{
    
if(
logActivity(
$conn,
$user_id,
"Uploaded File : ".$file_title,
$risk_score,
$decision
))
{
    header("Location: my_files.php?success=1");
    exit();
}
else
{
    die(mysqli_error($conn));
}

}
else
{
echo "Database Error.";
}

}
else
{
echo "File Upload Failed.";
}

?>