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

if(isset($_POST['update']))
{
    $permission = $_POST['permission'];

    $file_sql = "SELECT files.file_name
                 FROM file_access
                 INNER JOIN files
                 ON file_access.file_id = files.file_id
                 WHERE file_access.access_id = '$access_id'";

    $file_result = mysqli_query($conn, $file_sql);

    $file = mysqli_fetch_assoc($file_result);

    $sql = "UPDATE file_access
            SET permission='$permission'
            WHERE access_id='$access_id'";

    if(mysqli_query($conn, $sql))
    {
        logActivity(
            $conn,
            $_SESSION['user_id'],
            "Changed permission of file: " . $file['file_name']
        );

        header("Location: shared_by_me.php");
        exit();
    }
}
?>

<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8">
<title>Change Permission</title>

<link rel="stylesheet" href="../assets/css/navbar.css">

<style>

body{
    margin:0;
    padding:0;
    background:#f4f7fc;
    font-family:'Segoe UI',sans-serif;
}

.container{
    max-width:600px;
    margin:50px auto;
}

.card{
    background:white;
    padding:30px;
    border-radius:20px;
    box-shadow:0 5px 20px rgba(0,0,0,0.08);
}

h2{
    color:#2563eb;
    margin-bottom:25px;
}

label{
    display:block;
    margin-bottom:10px;
    font-weight:600;
}

select{
    width:100%;
    padding:12px;
    border:1px solid #ccc;
    border-radius:8px;
    margin-bottom:20px;
}

button{
    background:#2563eb;
    color:white;
    border:none;
    padding:12px 20px;
    border-radius:8px;
    cursor:pointer;
}

button:hover{
    background:#1d4ed8;
}

.back-btn{
    display:inline-block;
    margin-top:20px;
    color:#2563eb;
    text-decoration:none;
}

</style>

</head>
<body>

<?php include("../includes/navbar.php"); ?>

<div class="container">

<div class="card">

<h2>Change Permission</h2>

<form method="POST">

<label>Select Permission</label>

<select name="permission">

    <option value="View">View</option>

    <option value="Download">Download</option>

</select>

<button type="submit" name="update">
    Update Permission
</button>

</form>

<a href="shared_by_me.php" class="back-btn">
← Back
</a>

</div>

</div>

</body>
</html>