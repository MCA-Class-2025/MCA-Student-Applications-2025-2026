<?php
include("user_auth.php");

$user_id = $_SESSION['user_id'];

$query = mysqli_query(
    $conn,
    "SELECT * FROM users WHERE user_id='$user_id'"
);

$user = mysqli_fetch_assoc($query);
?>

<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>My Account | SecureShare</title>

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
    background:#f4f7fc;
}

.navbar{
    background:white;
    padding:15px 40px;
    display:flex;
    justify-content:space-between;
    align-items:center;
    box-shadow:0 2px 10px rgba(0,0,0,0.08);
}

.logo{
    display:flex;
    align-items:center;
    gap:18px;
}

.logo img{
    width:55px;
    height:55px;
    object-fit:contain;
}

.logo h2{
    color:#2563eb;
    font-size:28px;
    font-weight:700;
}

.nav-links{
    display:flex;
    gap:12px;
}

.btn{
    text-decoration:none;
    padding:10px 18px;
    border-radius:8px;
    color:white;
}

.dashboard-btn{
    background:#2563eb;
}

.logout-btn{
    background:#ef4444;
}

.container{
    max-width:900px;
    margin:50px auto;
    padding:0 20px;
}

.account-card{
    background:white;
    border-radius:20px;
    padding:35px;
    box-shadow:0 5px 20px rgba(0,0,0,0.08);
}

.account-header{
    text-align:center;
    margin-bottom:30px;
}

.account-icon{
    font-size:70px;
    color:#2563eb;
}

.account-header h2{
    margin-top:10px;
}

.info-box{
    display:flex;
    justify-content:space-between;
    padding:18px;
    margin-bottom:12px;
    background:#f8fafc;
    border-radius:12px;
}

.label{
    font-weight:600;
    color:#374151;
}

.value{
    color:#111827;
}

.actions{
    margin-top:25px;
    display:flex;
    gap:15px;
    flex-wrap:wrap;
}

.action-btn{
    text-decoration:none;
    background:#2563eb;
    color:white;
    padding:12px 20px;
    border-radius:10px;
}

</style>
</head>
<body>

<div class="navbar">

    <div class="logo">
        
        <img src="../assets/images/logo.png" alt="SecureShare Logo">
        <h2>SecureShare</h2>
    
    </div>

    <div class="nav-links">

        <a href="user_dashboard.php"
           class="btn dashboard-btn">
           Dashboard
        </a>

        <a href="../auth/logout.php"
           class="btn logout-btn">
           Logout
        </a>

    </div>

</div>

<div class="container">

    <div class="account-card">

        <div class="account-header">

            <i class="bi bi-person-circle account-icon"></i>

            <h2>My Account</h2>

        </div>

        <div class="info-box">
            <span class="label">Username</span>
            <span class="value">
                <?php echo htmlspecialchars($user['username']); ?>
            </span>
        </div>

        <div class="info-box">
            <span class="label">Email</span>
            <span class="value">
                <?php echo htmlspecialchars($user['email']); ?>
            </span>
        </div>

        <div class="info-box">
            <span class="label">Role</span>
            <span class="value">
                <?php echo htmlspecialchars($user['role']); ?>
            </span>
        </div>

        <div class="info-box">
            <span class="label">Account Created</span>
            <span class="value">
                <?php echo $user['created_at']; ?>
            </span>
        </div>

        <div class="actions">

            <a href="change_password.php"
               class="action-btn">
               Change Password
            </a>

        </div>

    </div>

</div>

</body>
</html>