<?php
include("user_auth.php");

require_once("../config/db.php");

$user_id = $_SESSION['user_id'];

$sql = "SELECT * FROM files
        WHERE user_id = '$user_id'
        ORDER BY upload_date DESC";

$result = mysqli_query($conn, $sql);
?>

<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>My Files</title>

<link rel="stylesheet" href="../assets/css/navbar.css">

<link rel="stylesheet"
href="https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.3/font/bootstrap-icons.min.css">

<style>

*{
    margin:0;
    padding:0;
    box-sizing:border-box;
    font-family:'Segoe UI',sans-serif;
}

body{
    margin:0;
    padding:0;
    background:#f4f7fc;
}

.container{
    max-width:1200px;
    margin:50px auto;
    padding:0 20px;
}


.files-grid{
    display:grid;
    grid-template-columns:repeat(auto-fill,minmax(320px,1fr));
    gap:25px;
}

.file-card{
    background:white;
    padding:25px;
    border-radius:20px;
    box-shadow:0 5px 20px rgba(0,0,0,0.08);
}

.file-icon{
    font-size:40px;
    color:#2563eb;
    margin-bottom:15px;
}

.file-name{
    font-size:22px;
    font-weight:600;
    margin-bottom:15px;

    overflow-wrap:break-word;
    word-wrap:break-word;
    line-height:1.4;

    min-height:95px;
}

.file-info{
    color:#6b7280;
    margin-bottom:8px;
}

.actions{
    margin-top:20px;
    display:flex;
    gap:10px;
    flex-wrap:wrap;
}

.btn{
    text-decoration:none;
    padding:10px 15px;
    border-radius:8px;
    color:white;
    font-size:14px;
}

.view-btn{
    background:#2563eb;
}

.share-btn{
    background:#f59e0b;
}

.download-btn{
    background:#10b981;
}

.delete-btn{
    background:#ef4444;
}

.empty-card{
    background:white;
    padding:40px;
    border-radius:20px;
    text-align:center;
    box-shadow:0 5px 20px rgba(0,0,0,0.08);
}

.success-message{
    background:#dcfce7;
    color:#166534;
    padding:15px;
    border-radius:10px;
    margin-bottom:20px;
}

</style>
</head>
<body>

<?php include("../includes/navbar.php"); ?>

<div class="container">

<?php
if(isset($_GET['success']))
{
    echo "<div class='success-message'>
            File uploaded successfully.
          </div>";
}
?>

<h2 style="
color:#2563eb;
margin-bottom:30px;
font-size:42px;
">
My Files
</h2>

<?php
if(mysqli_num_rows($result) > 0)
{
?>

<div class="files-grid">

<?php
while($row = mysqli_fetch_assoc($result))
{
?>

<div class="file-card">

    <div class="file-icon">
        <i class="bi bi-file-earmark"></i>
    </div>

    <div class="file-name">
        <?php echo htmlspecialchars($row['file_name']); ?>
    </div>

    <div class="file-info">
        Type: <?php echo strtoupper($row['file_type']); ?>
    </div>

    <div class="file-info">
        Classification:
        <?php echo $row['classification']; ?>
    </div>

    <div class="file-info">
        Uploaded:
        <?php echo date("d-m-Y", strtotime($row['upload_date'])); ?>
    </div>

    <div class="actions">

        <a href="view_file.php?id=<?php echo $row['file_id']; ?>"
        class="btn view-btn"
        target="_blank">
        View
        </a>

        <a href="share_file.php?id=<?php echo $row['file_id']; ?>"
        class="btn share-btn">
        Share
        </a>

        <a href="download_file.php?id=<?php echo $row['file_id']; ?>"
        class="btn download-btn">
        Download
        </a>

        <a href="delete_file.php?id=<?php echo $row['file_id']; ?>"
        class="btn delete-btn"
        onclick="return confirm('Delete this file?');">
        Delete
    </a>

    </div>

</div>

<?php
}
?>

</div>

<?php
}
else
{
?>

<div class="empty-card">
    No files uploaded yet.
</div>

<?php
}
?>

</div>

</body>
</html>