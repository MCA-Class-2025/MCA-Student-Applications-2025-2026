<?php
session_start();

if(!isset($_SESSION['user_id']))
{
    header("Location: ../auth/login.php");
    exit();
}

require_once("../config/db.php");
require_once("../includes/activity_logger.php");

$access_id = (int)$_GET['access_id'];
$user_id = $_SESSION['user_id'];

$file_sql = "SELECT files.file_name
             FROM file_access
             INNER JOIN files
             ON file_access.file_id = files.file_id
             WHERE file_access.access_id = '$access_id'
             AND file_access.granted_by = '$user_id'";

$file_result = mysqli_query($conn, $file_sql);

$file = mysqli_fetch_assoc($file_result);

$sql = "DELETE FROM file_access
        WHERE access_id = '$access_id'
        AND granted_by = '$user_id'";

if(mysqli_query($conn, $sql))
{
    logActivity(
        $conn,
        $user_id,
        "Unshared file: " . $file['file_name']
    );

    header("Location: shared_by_me.php");
    exit();
}
else
{
    echo "Failed to unshare file.";
}
?>