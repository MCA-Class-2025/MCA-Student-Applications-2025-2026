<?php

include("../config/db.php");

$username = trim($_POST['username']);
$email = trim($_POST['email']);

if(!filter_var($email, FILTER_VALIDATE_EMAIL))
{
    die("Invalid email address");
}

$password = $_POST['password'];

if(strlen($password) < 8)
{
    die("Password must contain at least 8 characters");
}

$confirm_password = $_POST['confirm_password'];

if($password != $confirm_password)
{
    die("Passwords do not match");
}

$check = mysqli_query(
    $conn,
    "SELECT * FROM users WHERE email='$email'"
);

if(mysqli_num_rows($check) > 0)
{
    die("Email already exists");
}

$hashed_password = password_hash(
    $password,
    PASSWORD_DEFAULT
);

$sql = "INSERT INTO users
(username,email,password,role,account_status)
VALUES
('$username','$email','$hashed_password','user','Active')";

if(mysqli_query($conn,$sql))
{
    $user_id = mysqli_insert_id($conn);

    $ip = $_SERVER['REMOTE_ADDR'];

    mysqli_query(
        $conn,
        "INSERT INTO user_security
        (user_id,device_type,ip_address,failed_attempts,last_login)
        VALUES
        ($user_id,'Unknown','$ip',0,NOW())"
    );

    header("Location: login.php");
    exit();
}
else
{
    echo "Registration Failed";
}

?>