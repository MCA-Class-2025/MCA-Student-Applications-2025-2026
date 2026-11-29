<?php
include("user_auth.php");

$user_id = $_SESSION['user_id'];

$sql = "SELECT files.*,
               file_access.permission,
               users.username AS shared_by_name,
               users.email AS shared_by_email
        FROM files

        INNER JOIN file_access
        ON files.file_id = file_access.file_id

        INNER JOIN users
        ON file_access.granted_by = users.user_id

        WHERE file_access.user_id = '$user_id'";

$result = mysqli_query($conn, $sql);
?>

<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8">
<title>Shared Files</title>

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
}

h2{
    color:#2563eb;
    margin-bottom:20px;
}

.empty{
    color:#6b7280;
}

.back-btn{
    display:inline-block;
    margin-top:20px;
    text-decoration:none;
    color:#2563eb;
}

.shared-file{
    padding:15px 0;
}

.shared-file h3{
    margin-bottom:10px;
}

.shared-file a{
    display:inline-block;
    margin-top:10px;
    background:#2563eb;
    color:white;
    text-decoration:none;
    padding:10px 15px;
    border-radius:8px;
}

.file-info{
    color:#6b7280;
    margin-bottom:8px;
    font-size:15px;
}

.action-btn{
    display:inline-block;
    text-decoration:none;
    background:#2563eb;
    color:white;
    padding:10px 18px;
    border-radius:8px;
    margin-right:10px;
    transition:0.3s;
}

.action-btn:hover{
    background:#1d4ed8;
}

</style>
</head>
<body>

<?php include("../includes/navbar.php"); ?>

<div class="container">

    <div class="card">

        <h2>Shared Files</h2>

        <?php
        if(mysqli_num_rows($result) > 0)
        {
            while($row = mysqli_fetch_assoc($result))
            {
        ?>

        <div class="shared-file">

            <h3>
                <?php echo htmlspecialchars($row['file_name']); ?>
            </h3>

            <p class="file-info">
                <strong>Shared By:</strong>
                <?php echo htmlspecialchars($row['shared_by_name']); ?>
            </p>

            <p class="file-info">
                <strong>Email:</strong>
                <?php echo htmlspecialchars($row['shared_by_email']); ?>
            </p>

            <p class="file-info">
                <strong>Permission:</strong>
                <?php echo htmlspecialchars($row['permission']); ?>
            </p>

            <p class="file-info">
                <strong>Type:</strong>
                <?php echo strtoupper($row['file_type']); ?>
            </p>

            <p class="file-info">
                <strong>Classification:</strong>
                <?php echo htmlspecialchars($row['classification']); ?>
            </p>

            <div style="margin-top:15px;">

                <a href="view_file.php?id=<?php echo $row['file_id']; ?>"
                   class="action-btn">
                    View File
                </a>

                <?php
                if($row['permission'] == "Download")
                {
                ?>

                <a href="download_file.php?id=<?php echo $row['file_id']; ?>"
                   class="action-btn">
                    Download File
                </a>

                <?php
                }
                ?>

            </div>

        </div>

        <hr style="margin:20px 0;">

        <?php
            }
        }
        else
        {
        ?>

        <p class="empty">
            No files shared yet.
        </p>

        <?php
        }
        ?>

        <a href="user_dashboard.php" class="back-btn">
            ← Back to Dashboard
        </a>

    </div>

</div>

</body>
</html>