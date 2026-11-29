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

$file_id = $_POST['file_id'];
$email = mysqli_real_escape_string($conn,$_POST['email']);
$permission = $_POST['permission'];

$granted_by = $_SESSION['user_id'];
$sender_name = $_SESSION['username'];

/* ===========================================
   GET USER SECURITY INFORMATION
=========================================== */

$security = mysqli_fetch_assoc(mysqli_query(
$conn,
"SELECT * FROM user_security WHERE user_id='$granted_by'"
));

$failed_attempts = $security['failed_attempts'];

/* ===========================================
   GET USER PRIVILEGE
=========================================== */

$user = mysqli_fetch_assoc(mysqli_query(
$conn,
"SELECT privilege_level FROM users WHERE user_id='$granted_by'"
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
'$granted_by',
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
    die("File sharing denied because the user is classified as High Risk.");
}

/* ===========================================
   FIND RECEIVER
=========================================== */

$user_sql = "SELECT user_id
FROM users
WHERE email='$email'";

$user_result = mysqli_query($conn,$user_sql);

if(mysqli_num_rows($user_result)==0)
{
    die("User not found.");
}

$receiver = mysqli_fetch_assoc($user_result);

$receiver_id = $receiver['user_id'];

/* ===========================================
   GET FILE
=========================================== */

$file_sql = "SELECT file_name
FROM files
WHERE file_id='$file_id'";

$file_result = mysqli_query($conn,$file_sql);

$file = mysqli_fetch_assoc($file_result);

$file_name = $file['file_name'];

/* ===========================================
   CHECK ALREADY SHARED
=========================================== */

$check_sql = "SELECT *
FROM file_access
WHERE file_id='$file_id'
AND user_id='$receiver_id'";

$check_result = mysqli_query($conn,$check_sql);

if(mysqli_num_rows($check_result)>0)
{
    die("File already shared with this user.");
}

/* ===========================================
   SHARE FILE
=========================================== */

$share_sql = "INSERT INTO file_access
(file_id,user_id,permission,granted_by)
VALUES
(
'$file_id',
'$receiver_id',
'$permission',
'$granted_by'
)";

if(mysqli_query($conn,$share_sql))
{

logActivity(
$conn,
$granted_by,
"Shared file: ".$file_name." with ".$email,
$risk_score,
$decision
);

$message =
$sender_name.
" shared \"".
$file_name.
"\" with you. Permission: ".
$permission;

mysqli_query($conn,"
INSERT INTO notifications
(user_id,sender_id,file_id,message)
VALUES
(
'$receiver_id',
'$granted_by',
'$file_id',
'$message'
)
");

header("Location: shared_by_me.php?shared=1");
exit();

}
else
{
echo "Sharing failed.";
}

?>