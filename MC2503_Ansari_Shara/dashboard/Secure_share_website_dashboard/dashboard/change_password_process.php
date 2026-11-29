<?php

session_start();

include("../config/db.php");

$user_id = $_SESSION['user_id'];

$current_password = $_POST['current_password'];
$new_password = $_POST['new_password'];

if(strlen($new_password) < 8)
{
    die("Password must be at least 8 characters");
}

$query =
mysqli_query(
$conn,
"SELECT * FROM users WHERE user_id='$user_id'"
);

$user = mysqli_fetch_assoc($query);

if(!password_verify(
$current_password,
$user['password']
))
{
    die("Current password is incorrect");
}

$new_hash =
password_hash(
$new_password,
PASSWORD_DEFAULT
);

mysqli_query(
$conn,
"UPDATE users
SET password='$new_hash'
WHERE user_id='$user_id'"
);

header("Location: account.php");
exit();

?>