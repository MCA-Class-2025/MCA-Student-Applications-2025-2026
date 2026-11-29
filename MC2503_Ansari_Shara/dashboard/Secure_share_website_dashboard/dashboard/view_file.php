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
        WHERE file_id='$file_id'";

$result = mysqli_query($conn,$sql);

if(mysqli_num_rows($result)==0)
{
    die("File not found.");
}

$file = mysqli_fetch_assoc($result);

$file_path = "../" . $file['file_path'];

if(file_exists($file_path))
{
    $extension =
    strtolower(pathinfo(
        $file_path,
        PATHINFO_EXTENSION
    ));

    if($extension == "pdf")
        {
            header("Content-Type: application/pdf");
            header("Content-Disposition: inline");
        }
    elseif($extension == "jpg" || $extension == "jpeg")
        {
            header("Content-Type: image/jpeg");
            header("Content-Disposition: inline");
        }
    elseif($extension == "png")
        {
            header("Content-Type: image/png");
            header("Content-Disposition: inline");
        }
    elseif($extension == "gif")
        {
            header("Content-Type: image/gif");
            header("Content-Disposition: inline");
        }
    else
        {
            header("Content-Type: application/octet-stream");
            header("Content-Disposition: attachment");
        }

    logActivity(
        $conn,
        $_SESSION['user_id'],
        "Viewed file: " . $file['file_name']
    );

    readfile($file_path);
    exit();
}
else
{
    echo "File does not exist.";
}
?>