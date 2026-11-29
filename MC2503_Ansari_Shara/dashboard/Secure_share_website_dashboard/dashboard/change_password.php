<?php
include("user_auth.php");
?>

<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Change Password</title>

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

.container{
    width:100%;
    min-height:100vh;
    display:flex;
    justify-content:center;
    align-items:center;
}

.card{
    width:500px;
    background:white;
    padding:35px;
    border-radius:20px;
    box-shadow:0 5px 20px rgba(0,0,0,0.08);
}

.card h2{
    text-align:center;
    margin-bottom:25px;
    color:#2563eb;
}

.form-group{
    margin-bottom:18px;
}

label{
    display:block;
    margin-bottom:8px;
    font-weight:600;
}

.form-control{
    width:100%;
    padding:14px;
    border:1px solid #d1d5db;
    border-radius:12px;
    outline:none;
}

.password-box{
    position:relative;
}

.password-box .form-control{
    padding-right:50px;
}

.toggle-password{
    position:absolute;
    right:15px;
    top:50%;
    transform:translateY(-50%);
    cursor:pointer;
    font-size:20px;
    color:#6b7280;
}

.btn{
    width:100%;
    background:#2563eb;
    color:white;
    border:none;
    padding:14px;
    border-radius:12px;
    cursor:pointer;
    font-size:16px;
}

.btn:hover{
    background:#1d4ed8;
}

.error{
    color:red;
    font-size:14px;
    margin-top:5px;
}

.back-link{
    display:block;
    text-align:center;
    margin-top:15px;
    text-decoration:none;
    color:#2563eb;
}

</style>
</head>
<body>

<div class="container">

<div class="card">

<h2>Change Password</h2>

<form action="change_password_process.php"
      method="POST"
      onsubmit="return validateForm()">

<div class="form-group">
<label>Current Password</label>

<div class="password-box">
<input type="password"
       name="current_password"
       id="current_password"
       class="form-control"
       required>

<i class="bi bi-eye-slash toggle-password"
onclick="togglePassword('current_password', this)">
</i>
</div>
</div>

<div class="form-group">
<label>New Password</label>

<div class="password-box">
<input type="password"
       name="new_password"
       id="new_password"
       class="form-control"
       minlength="8"
       required>

<i class="bi bi-eye-slash toggle-password"
onclick="togglePassword('new_password', this)">
</i>
</div>
</div>

<div class="form-group">
<label>Confirm New Password</label>

<div class="password-box">
<input type="password"
       id="confirm_password"
       class="form-control"
       minlength="8"
       required>

<i class="bi bi-eye-slash toggle-password"
onclick="togglePassword('confirm_password', this)">
</i>
</div>

<p id="error-message" class="error"></p>

</div>

<button type="submit" class="btn">
Update Password
</button>

</form>

<a href="account.php" class="back-link">
Back to Account
</a>

</div>
</div>

<script>

function togglePassword(id, icon)
{
    let field = document.getElementById(id);

    if(field.type === "password")
    {
        field.type = "text";
        icon.classList.remove("bi-eye-slash");
        icon.classList.add("bi-eye");
    }
    else
    {
        field.type = "password";
        icon.classList.remove("bi-eye");
        icon.classList.add("bi-eye-slash");
    }
}

function validateForm()
{
    let newPass =
    document.getElementById("new_password").value;

    let confirmPass =
    document.getElementById("confirm_password").value;

    let error =
    document.getElementById("error-message");

    error.innerHTML = "";

    if(newPass.length < 8)
    {
        error.innerHTML =
        "Password must be at least 8 characters";
        return false;
    }

    if(newPass !== confirmPass)
    {
        error.innerHTML =
        "Passwords do not match";
        return false;
    }

    return true;
}

</script>

</body>
</html>