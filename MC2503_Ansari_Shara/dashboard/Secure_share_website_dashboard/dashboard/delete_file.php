<?php
session_start();

if(!isset($_SESSION['user_id']))
{
    header("Location: ../auth/login.php");
    exit();
}

require_once("../config/db.php");
require_once("../includes/activity_logger.php");

$file_id = (int)$_GET['id'];

$sql = "SELECT * FROM files
        WHERE file_id='$file_id'
        AND user_id='{$_SESSION['user_id']}'";

$result = mysqli_query($conn,$sql);

if(mysqli_num_rows($result)==0)
{
    die("File not found.");
}

$file = mysqli_fetch_assoc($result);

$file_path = "../" . $file['file_path'];

if(file_exists($file_path))
{
    unlink($file_path);
    
    logActivity(
        $conn,
        $_SESSION['user_id'],
        "Deleted file: " . $file['file_name']
        );
}

mysqli_query(
    $conn,
    "DELETE FROM files WHERE file_id='$file_id'"
);

header("Location: my_files.php");
exit();
?>