<?php

session_start();

include("../config/db.php");
require_once("../includes/activity_logger.php");
require_once("../includes/risk_assessment.php");

$email = trim($_POST['email']);
$password = $_POST['password'];

$sql = "SELECT * FROM users WHERE email='$email'";
$result = mysqli_query($conn, $sql);

if(mysqli_num_rows($result) == 1)
{
    $user = mysqli_fetch_assoc($result);

    if(password_verify($password, $user['password']))
    {

        // =====================================
        // Get User Security Information
        // =====================================

        $user_id = $user['user_id'];

        $security_sql = "SELECT * FROM user_security WHERE user_id='$user_id'";
        $security_result = mysqli_query($conn, $security_sql);

        if(mysqli_num_rows($security_result) > 0)
        {
            $security = mysqli_fetch_assoc($security_result);
            $failed_attempts = $security['failed_attempts'];
        }
        else
        {
            $failed_attempts = 0;
        }

        // =====================================
        // Read Historical Behaviour
        // =====================================

        $dataset_sql = "
        SELECT
        AVG(session_duration) AS session_duration,
        AVG(suspicious_activity) AS suspicious_activity,
        AVG(blocked) AS blocked
        FROM cybersecurity_dataset
        WHERE failed_attempts='$failed_attempts'
        ";

        $dataset_result = mysqli_query($conn,$dataset_sql);

        if($dataset_result)
        {
            $dataset = mysqli_fetch_assoc($dataset_result);

            $session_duration = round($dataset['session_duration']);
            $suspicious_activity = round($dataset['suspicious_activity']);
            $blocked = round($dataset['blocked']);
        }
        else
        {
            $session_duration = 0;
            $suspicious_activity = 0;
            $blocked = 0;
        }

        // =====================================
        // User Privilege
        // =====================================

        $privilege_level = $user['privilege_level'];

        // =====================================
        // Responsible AI Risk Assessment
        // =====================================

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

        // =====================================
        // Save Risk Assessment
        // =====================================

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

        // =====================================
        // Update Security
        // =====================================

        $ip = $_SERVER['REMOTE_ADDR'];

        $user_agent = $_SERVER['HTTP_USER_AGENT'];

        if(stripos($user_agent,"Mobile") !== false)
        {
            $device_type = "Mobile";
        }
        else
        {
            $device_type = "Desktop";
        }

        mysqli_query($conn,"
        UPDATE user_security
        SET
        failed_attempts=0,
        last_login=NOW(),
        ip_address='$ip',
        device_type='$device_type'
        WHERE user_id='$user_id'
        ");

        // =====================================
        // Zero Trust Decision
        // =====================================

        if($decision == "Deny")
        {
            die("Access Denied. High Risk Activity Detected.");
        }

        // =====================================
        // Check Blocked Account
        // =====================================

        if($user['account_status']=="Blocked")
        {
            die("Your account has been blocked by the administrator.");
        }

        // =====================================
        // Create Session
        // =====================================

        $_SESSION['user_id'] = $user['user_id'];
        $_SESSION['username'] = $user['username'];
        $_SESSION['role'] = $user['role'];

        // =====================================
        // Audit Log
        // =====================================

        logActivity(
            $conn,
            $user_id,
            "User logged in",
            $risk_score,
            $decision
        );

        // =====================================
        // Redirect
        // =====================================

        if($user['role']=="admin")
        {
            header("Location: ../admin/dashboard.php");
        }
        else
        {
            header("Location: ../dashboard/user_dashboard.php");
        }

        exit();

    }
    else
    {
        // =====================================
        // Wrong Password
        // =====================================

        $user_id = $user['user_id'];

        mysqli_query($conn,"
        UPDATE user_security
        SET failed_attempts = failed_attempts + 1
        WHERE user_id='$user_id'
        ");
    }
}

echo "Invalid Email or Password";

?>