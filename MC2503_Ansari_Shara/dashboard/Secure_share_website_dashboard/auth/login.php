<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Login | SecureShare</title>

    <link rel="stylesheet" href="../assets/css/style.css">

    <link rel="stylesheet"
    href="https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.3/font/bootstrap-icons.min.css">
</head>
<body>

<div class="container">

    <div class="card">

        <div class="logo">
            <h1>SecureShare</h1>
            <p>Login to your account</p>
        </div>

        <form action="login_process.php" method="POST">

            <div class="form-group">
                <label>Email</label>

                <input
                    type="email"
                    name="email"
                    class="form-control"
                    placeholder="Enter your email"
                    required>
            </div>

            <div class="form-group">
                <label>Password</label>

                <div class="password-box">

                    <input
                        type="password"
                        name="password"
                        id="password"
                        class="form-control"
                        placeholder="Enter password"
                        required>

                    <i class="bi bi-eye-slash toggle-password"
                       onclick="togglePassword('password', this)">
                    </i>

                </div>
            </div>

            <button type="submit" class="btn">
                Login
            </button>

        </form>

        <div class="link">
            Don't have an account?
            <a href="register.php">Register</a>
        </div>

    </div>

</div>

<script>
function togglePassword(id, icon)
{
    const field = document.getElementById(id);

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
</script>

</body>
</html>