<?php

session_start();

require_once("../config/db.php");
require_once("../includes/activity_logger.php");

if(isset($_SESSION['user_id']))
{
    logActivity(
        $conn,
        $_SESSION['user_id'],
        "User logged out"
    );
}

session_unset();
session_destroy();

header("Location: login.php");
exit();

?>