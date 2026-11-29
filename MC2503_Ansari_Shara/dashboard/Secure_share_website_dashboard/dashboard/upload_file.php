<?php
include("user_auth.php");
?>

<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Upload File</title>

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
    background:#f4f7fc;
}

.container{
    max-width:800px;
    margin:40px auto;
}

.card{
    background:white;
    padding:35px;
    border-radius:20px;
    box-shadow:0 5px 20px rgba(0,0,0,0.08);
}

h2{
    margin-bottom:25px;
    color:#2563eb;
}

.form-group{
    margin-bottom:20px;
}

label{
    display:block;
    margin-bottom:8px;
    font-weight:600;
}

input[type="text"],
input[type="file"],
select{
    width:100%;
    padding:14px;
    border:1px solid #d1d5db;
    border-radius:10px;
}

.btn{
    background:#2563eb;
    color:white;
    border:none;
    padding:12px 20px;
    border-radius:10px;
    cursor:pointer;
}

.back-btn{
    display:inline-block;
    margin-top:20px;
    text-decoration:none;
    color:#2563eb;
}

</style>
</head>
<body>

<?php include("../includes/navbar.php"); ?>

<div class="container">

<div class="card">

<h2>Upload File</h2>

<form action="upload_process.php"
      method="POST"
      enctype="multipart/form-data">

    <div class="form-group">
        <label>File Title</label>

        <input type="text"
               name="file_title"
               id="file_title"
               class="form-control"
               required>
    </div>

    <div class="form-group">
        <label>Select File</label>

        <input type="file"
               name="uploaded_file"
               id="uploaded_file"
               class="form-control"
               required>
    </div>

    <div class="form-group">
        <label>Classification</label>

        <select name="classification"
                class="form-control"
                required>

            <option value="Public">Public</option>
            <option value="Internal">Internal</option>
            <option value="Confidential">Confidential</option>

        </select>
    </div>

    <button type="submit" class="btn">
        Upload File
    </button>

</form>

<a href="user_dashboard.php" class="back-btn">
← Back to Dashboard
</a>

</div>

</div>

<script>

document
.getElementById("uploaded_file")
.addEventListener("change", function()
{
    let titleBox =
    document.getElementById("file_title");

    if(titleBox.value.trim() === "")
    {
        let fileName = this.files[0].name;

        let title =
        fileName.substring(
            0,
            fileName.lastIndexOf(".")
        );

        titleBox.value = title;
    }
});

</script>

</body>
</html>