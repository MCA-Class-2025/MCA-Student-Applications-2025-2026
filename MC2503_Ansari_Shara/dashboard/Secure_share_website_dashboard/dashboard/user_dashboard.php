<?php
include("user_auth.php");

$username = $_SESSION['username'];
$user_id = $_SESSION['user_id'];

$file_query =
"SELECT COUNT(*) AS total_files
 FROM files
 WHERE user_id = '$user_id'";

$file_result =
mysqli_query($conn, $file_query);

$file_data =
mysqli_fetch_assoc($file_result);

$total_files =
$file_data['total_files'];

$notification_sql = "SELECT *
                     FROM notifications
                     WHERE user_id = '$user_id'
                     AND status = 'Unread'
                     ORDER BY created_at DESC";

$notification_result =
mysqli_query($conn, $notification_sql);

$notification_count =
mysqli_num_rows($notification_result);

$shared_by_query =
"SELECT COUNT(*) AS shared_by_me
 FROM file_access
 WHERE granted_by = '$user_id'";

$shared_by_result =
mysqli_query($conn, $shared_by_query);

$shared_by_data =
mysqli_fetch_assoc($shared_by_result);

$shared_by_me =
$shared_by_data['shared_by_me'];

$shared_with_query =
"SELECT COUNT(*) AS shared_with_me
 FROM file_access
 WHERE user_id = '$user_id'";

$shared_with_result =
mysqli_query($conn, $shared_with_query);

$shared_with_data =
mysqli_fetch_assoc($shared_with_result);

$shared_with_me =
$shared_with_data['shared_with_me'];

$activity_sql = "SELECT activity, timestamp
                 FROM audit_logs
                 WHERE user_id = '$user_id'
                 ORDER BY timestamp DESC
                 LIMIT 5";

$activity_result = mysqli_query($conn, $activity_sql);

?>

<!DOCTYPE html>

<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">

<link rel="stylesheet" href="../assets/css/navbar.css">

<title>Dashboard | SecureShare</title>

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

/* Main Container */

.container{
    max-width:1200px;
    margin:40px auto;
    padding:0 20px;
}

.welcome-card{
    background:white;
    padding:30px;
    border-radius:20px;
    box-shadow:0 5px 20px rgba(0,0,0,0.08);
    margin-bottom:30px;
}

.welcome-card h2{
    color:#111827;
    margin-bottom:10px;
}

.welcome-card p{
    color:#6b7280;
}

/* Quick Actions */

.quick-actions{
    display:flex;
    gap:15px;
    margin-top:25px;
    flex-wrap:wrap;
}

.action-btn{
    text-decoration:none;
    background:#2563eb;
    color:white;
    padding:12px 20px;
    border-radius:10px;
    transition:0.3s;
}

.action-btn:hover{
    background:#1d4ed8;
}

/* Stats */

.stats{
    display:grid;
    grid-template-columns:repeat(auto-fit,minmax(250px,1fr));
    gap:20px;
    margin-bottom:30px;
}

.card{
    background:white;
    padding:25px;
    border-radius:20px;
    box-shadow:0 5px 20px rgba(0,0,0,0.08);
}

.card h3{
    color:#6b7280;
    font-size:16px;
}

.number{
    font-size:36px;
    font-weight:bold;
    margin-top:10px;
    color:#2563eb;
}

/* Activity */

.section{
    background:white;
    padding:25px;
    border-radius:20px;
    box-shadow:0 5px 20px rgba(0,0,0,0.08);
}

.section h3{
    margin-bottom:20px;
}

.activity{
    padding:18px 0;
    border-bottom:1px solid #e5e7eb;
}

.activity:last-child{
    border-bottom:none;
}

.activity-title{
    font-size:16px;
    font-weight:600;
    color:#111827;
}

.activity-time{
    margin-top:6px;
    color:#6b7280;
    font-size:14px;
}

.popup-overlay{

    position:fixed;

    top:0;

    left:0;

    width:100%;

    height:100%;

    background:rgba(0,0,0,.45);

    display:flex;

    justify-content:center;

    align-items:center;

    z-index:9999;

}

.popup{

    width:550px;

    background:white;

    border-radius:18px;

    padding:30px;

    box-shadow:0 5px 20px rgba(0,0,0,.25);

}

.popup h2{

    color:#2563eb;

    margin-bottom:25px;

}

.popup-notification{

    padding:15px;

    margin-bottom:10px;

    background:#f9fafb;

    border-radius:8px;

    color:#111827;

    font-size:16px;

}

.popup-more{

    margin-top:20px;

    color:#6b7280;

}

.popup-buttons{

    margin-top:30px;

    display:flex;

    justify-content:flex-end;

    gap:15px;

}

.popup-buttons a{

    background:#2563eb;

    color:white;

    text-decoration:none;

    padding:10px 18px;

    border-radius:8px;

}

.popup-buttons button{

    background:#ef4444;

    color:white;

    border:none;

    padding:10px 18px;

    border-radius:8px;

    cursor:pointer;

}

</style>

</head>
<body>

<?php include("../includes/navbar.php"); ?>

<div class="container">

<div class="welcome-card">

    <h2>
        Welcome,
        <?php echo htmlspecialchars($username); ?>
    </h2>

    <p>
        Secure File Sharing Platform with
        Zero Trust Access Control
    </p>

    <div class="quick-actions">

        <a href="upload_file.php" class="action-btn">
            Upload File
        </a>

        <a href="my_files.php" class="action-btn">
            My Files
        </a>

        <a href="shared_files.php" class="action-btn">
            Shared Files
        </a>
        
        <a href="shared_by_me.php" class="action-btn">
            Shared By Me
        </a>

    </div>

</div>

<div class="stats">

    <div class="card">
        <h3>Uploaded Files</h3>
        <div class="number">
            <?php echo $total_files; ?>
        </div>
    </div>

    <div class="card">
        <h3>Shared By Me</h3>
        <div class="number">
            <?php echo $shared_by_me; ?>
        </div>
    </div>

    <div class="card">
        <h3>Shared With Me</h3>
        <div class="number">
            <?php echo $shared_with_me; ?>
        </div>
    </div>

</div>

<div class="section">

    <h3>
        <i class="bi bi-clock-history"></i>
        Recent Activity
    </h3>

    <?php
    if(mysqli_num_rows($activity_result) > 0)
    {
        while($activity = mysqli_fetch_assoc($activity_result))
        {
    ?>

        <div class="activity">
            <?php
            
            $text = $activity['activity'];
            $text = str_replace("Uploaded file: ", 'Uploaded "', $text);
            $text = str_replace("Deleted file: ", 'Deleted "', $text);
            $text = str_replace("Downloaded file: ", 'Downloaded "', $text);
            $text = str_replace("Viewed file: ", 'Viewed "', $text);
            $text = str_replace("Changed permission of file: ", 'Changed permission for "', $text);
            $text = str_replace("Unshared file: ", 'Unshared "', $text);
            if(strpos($text, "Shared file: ") === 0)
                {
                    $text = str_replace("Shared file: ", 'Shared "', $text);
                    $text = str_replace(" with ", '" with ', $text);
                }
            if(
                strpos($activity['activity'], "Uploaded file:") === 0 ||
                strpos($activity['activity'], "Deleted file:") === 0 ||
                strpos($activity['activity'], "Downloaded file:") === 0 ||
                strpos($activity['activity'], "Viewed file:") === 0 ||
                strpos($activity['activity'], "Changed permission of file:") === 0 ||
                strpos($activity['activity'], "Unshared file:") === 0
            )
            
            {
                $text .= '"';
            }
            ?>
            <div class="activity-title">
                <?php echo htmlspecialchars($text); ?>
            </div>
            
            <div class="activity-time">
                
                <?php
                echo date(
                    "d M Y • h:i A",
                    strtotime($activity['timestamp'])
                    );
                ?>
            </div>
        </div>

    <?php
        }
    }
    else
    {
    ?>

        <div class="activity">
            No recent activity found.
        </div>

    <?php
    }
    ?>

</div>

</div>

<?php
if($notification_count > 0)
{
?>

<div id="notificationPopup" class="popup-overlay">

    <div class="popup">

        <h2>
            🔔 SecureShare Notifications
        </h2>

        <?php
$popup_sql = "SELECT *
              FROM notifications
              WHERE user_id = '$user_id'
              AND status = 'Unread'
              ORDER BY created_at DESC
              LIMIT 3";

$popup_result = mysqli_query($conn, $popup_sql);

while($row = mysqli_fetch_assoc($popup_result))
{
?>

        <div class="popup-notification">

            ●
            <?php
            echo htmlspecialchars($row['message']);
            ?>

        </div>

        <?php

        }

        if($notification_count > 3)
        {
        ?>

        <div class="popup-more">

            +<?php echo $notification_count - 3; ?>
            more notifications...

        </div>

        <?php
        }
        ?>

        <div class="popup-buttons">

            <a href="notifications.php">

                View Notifications

            </a>

            <button onclick="closePopup()">

                Close

            </button>

        </div>

    </div>

</div>

<?php
}
?>

<script>

function closePopup()
{
    document
    .getElementById("notificationPopup")
    .style.display = "none";
}

</script>

</body>
</html>
