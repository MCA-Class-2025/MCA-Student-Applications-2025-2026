<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Register | SecureShare</title>

    <link rel="stylesheet" href="../assets/css/style.css">

    <link rel="stylesheet"
    href="https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.3/font/bootstrap-icons.min.css">
</head>
<body>

<div class="container">

    <div class="card">

        <div class="logo">
            <h1>SecureShare</h1>
            <p>Create your account</p>
        </div>

        <form action="register_process.php"
              method="POST"
              onsubmit="return validateForm()">

            <div class="form-group">
                <label>Username</label>
                <input
                    type="text"
                    name="username"
                    class="form-control"
                    placeholder="Enter username"
                    required>
            </div>

            <div class="form-group">
                <label>Email</label>
                <input
                type="email"
                name="email"
                id="email"
                class="form-control"
                placeholder="Enter your email"
                required>
                <p id="email-error" class="error-text"></p>
            </div>
            
            <div class="form-group">
                <label>Password</label>
                <div class="password-box">
                    <input
                    type="password"
                    name="password"
                    id="password"
                    class="form-control"
                    placeholder="Create password"
                    minlength="8"
                    required>
                    
                    <i class="bi bi-eye-slash toggle-password"
                    onclick="togglePassword('password', this)">
                    </i>
                </div>
                <p id="password-strength-error" class="error-text"></p>
            </div>

            <div class="form-group">
                <label>Confirm Password</label>

                <div class="password-box">
                    <input
                        type="password"
                        name="confirm_password"
                        id="confirm_password"
                        class="form-control"
                        placeholder="Confirm password"
                        required>

                    <i class="bi bi-eye-slash toggle-password"
                       onclick="togglePassword('confirm_password', this)">
                    </i>
                </div>

                <p id="password-error" class="error-text"></p>
            </div>

            <button type="submit" class="btn">
                Register
            </button>

        </form>

        <div class="link">
            Already have an account?
            <a href="login.php">Login</a>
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

function validateForm()
{
    let email = document.getElementById("email").value.trim();
    let password = document.getElementById("password").value;
    let confirmPassword = document.getElementById("confirm_password").value;

    let emailError = document.getElementById("email-error");
    let passwordError = document.getElementById("password-error");
    let strengthError = document.getElementById("password-strength-error");

    emailError.innerHTML = "";
    passwordError.innerHTML = "";
    strengthError.innerHTML = "";

    let emailPattern = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

    if(!emailPattern.test(email))
    {
        emailError.innerHTML = "Enter a valid email address";
        return false;
    }

    if(password.length < 8)
    {
        strengthError.innerHTML =
        "Password must contain at least 8 characters";
        return false;
    }

    if(password !== confirmPassword)
    {
        passwordError.innerHTML =
        "Passwords do not match";
        return false;
    }

    return true;
}
</script>

</body>
</html>