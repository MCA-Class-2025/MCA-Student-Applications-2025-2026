<?php
include("user_auth.php");

$user_id = $_SESSION['user_id'];

$sql = "SELECT *
        FROM notifications
        WHERE user_id='$user_id'
        ORDER BY created_at DESC";

$result = mysqli_query($conn,$sql);

$update_sql = "UPDATE notifications
               SET status='Read'
               WHERE user_id='$user_id'";

mysqli_query($conn,$update_sql);
?>

<!DOCTYPE html>
<html>

<head>

<meta charset="UTF-8">

<title>Notifications</title>

<link rel="stylesheet"
href="../assets/css/navbar.css">

<link rel="stylesheet"
href="https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.3/font/bootstrap-icons.min.css">

<style>

body{
    margin:0;
    background:#f4f7fc;
    font-family:'Segoe UI',sans-serif;
}

.container{
    max-width:900px;
    margin:50px auto;
}

.card{
    background:white;
    padding:25px;
    border-radius:18px;
    box-shadow:0 5px 20px rgba(0,0,0,.08);
    margin-bottom:20px;
}

.title{
    color:#2563eb;
    margin-bottom:25px;
}

.message{
    font-size:17px;
}

.time{
    color:#6b7280;
    margin-top:10px;
}

.status{

    display:inline-block;

    margin-top:15px;

    padding:6px 12px;

    border-radius:20px;

    background:#dbeafe;

    color:#2563eb;

}

.empty{

    text-align:center;

    color:#6b7280;

}

</style>

</head>

<body>

<?php include("../includes/navbar.php"); ?>

<div class="container">

<h2 class="title">
🔔 Notifications
</h2>

<?php

if(mysqli_num_rows($result)>0)
{
    while($row=mysqli_fetch_assoc($result))
    {
?>

<div class="card">

<div class="message">

<?php
echo htmlspecialchars($row['message']);
?>

</div>

<div class="time">

<?php
echo $row['created_at'];
?>

</div>

<div class="status">

<?php
echo $row['status'];
?>

</div>

</div>

<?php
    }
}
else
{
?>

<div class="card empty">

No notifications.

</div>

<?php
}
?>

</div>

</body>

</html>