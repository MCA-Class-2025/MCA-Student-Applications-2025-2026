<?php
include("user_auth.php");

$user_id = $_SESSION['user_id'];

$sql = "SELECT
            file_access.access_id,
            files.file_name,
            files.file_type,
            file_access.permission,
            users.email
        FROM file_access

        INNER JOIN files
            ON file_access.file_id = files.file_id

        INNER JOIN users
            ON file_access.user_id = users.user_id

        WHERE file_access.granted_by = '$user_id'";

$result = mysqli_query($conn, $sql);
?>

<!DOCTYPE html>
<html>
<head>
<title>Shared By Me</title>

<link rel="stylesheet" href="../assets/css/navbar.css">

<link rel="stylesheet"
href="https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.3/font/bootstrap-icons.min.css">

<style>

body{
    margin:0;
    padding:0;
    background:#f4f7fc;
    font-family:'Segoe UI',sans-serif;
}

.container{
    max-width:1000px;
    margin:50px auto;
    padding:0 20px;
}

.card{
    background:white;
    padding:30px;
    border-radius:20px;
    box-shadow:0 5px 20px rgba(0,0,0,0.08);
    margin-bottom:20px;
}

h2{
    color:#2563eb;
    margin-bottom:25px;
}

.info{
    margin:8px 0;
    color:#374151;
}

.back-btn{
    text-decoration:none;
    color:#2563eb;
}

.action-buttons{
    margin-top:15px;
    display:flex;
    gap:10px;
    flex-wrap:wrap;
}

.change-btn{
    text-decoration:none;
    background:#f59e0b;
    color:white;
    padding:10px 16px;
    border-radius:8px;
    transition:0.3s;
}

.change-btn:hover{
    background:#d97706;
}

.unshare-btn{
    text-decoration:none;
    background:#ef4444;
    color:white;
    padding:10px 16px;
    border-radius:8px;
    transition:0.3s;
}

.unshare-btn:hover{
    background:#dc2626;
}

</style>
</head>
<body>

<?php include("../includes/navbar.php"); ?>

<div class="container">

<h2>Shared By Me</h2>

<?php
if(mysqli_num_rows($result) > 0)
{
    while($row = mysqli_fetch_assoc($result))
    {
?>

<div class="card">

    <h3>
        <?php echo htmlspecialchars($row['file_name']); ?>
    </h3>

    <p class="info">
        <strong>Shared With:</strong>
        <?php echo htmlspecialchars($row['email']); ?>
    </p>

    <p class="info">
        <strong>Permission:</strong>
        <?php echo htmlspecialchars($row['permission']); ?>
    </p>

    <div class="action-buttons">

    <a href="change_permission.php?access_id=<?php echo $row['access_id']; ?>"
       class="change-btn">
        Change Permission
    </a>

    <a href="unshare.php?access_id=<?php echo $row['access_id']; ?>"
       class="unshare-btn"
       onclick="return confirm('Are you sure you want to remove access for this user?');">
        Unshare
    </a>
    </div>

</div>

<?php
    }
}
else
{
?>

<div class="card">
    No files shared yet.
</div>

<?php
}
?>

<a href="user_dashboard.php" class="back-btn">
    ← Back to Dashboard
</a>

</div>

</body>
</html>