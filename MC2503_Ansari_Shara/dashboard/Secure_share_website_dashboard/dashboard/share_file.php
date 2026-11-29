<?php
include("user_auth.php");

$file_id = $_GET['id'];
?>

<!DOCTYPE html>
<html>
<head>
<title>Share File</title>

<style>

body{
    background:#f4f7fc;
    font-family:'Segoe UI',sans-serif;
}

.container{
    max-width:600px;
    margin:60px auto;
}

.card{
    background:white;
    padding:30px;
    border-radius:20px;
    box-shadow:0 5px 20px rgba(0,0,0,0.08);
}

input,
select{
    width:100%;
    padding:12px;
    margin-top:8px;
    margin-bottom:20px;
    border:1px solid #ddd;
    border-radius:10px;
}

button{
    background:#2563eb;
    color:white;
    border:none;
    padding:12px 20px;
    border-radius:10px;
    cursor:pointer;
}

</style>
</head>
<body>

<div class="container">

<div class="card">

<h2>Share File</h2>

<form action="share_file_process.php" method="POST">

<input type="hidden"
       name="file_id"
       value="<?php echo $file_id; ?>">

<label>Recipient Email</label>

<input type="email"
       name="email"
       required>

<label>Permission</label>

<select name="permission">

    <option value="View">
        View
    </option>

    <option value="Download">
        Download
    </option>

</select>

<button type="submit">
    Share File
</button>

</form>

</div>

</div>

</body>
</html>