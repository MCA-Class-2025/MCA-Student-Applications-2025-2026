<?php
set_time_limit(360);

header("Content-Type: application/json");

// ==========================================
// Check Request
// ==========================================

if ($_SERVER["REQUEST_METHOD"] !== "POST") {

    echo json_encode([
        "status" => "error",
        "message" => "Invalid request."
    ]);

    exit;
}


// ==========================================
// Read Question
// ==========================================

$question = trim($_POST["question"] ?? "");

if ($question === "") {

    echo json_encode([
        "status" => "error",
        "message" => "Question cannot be empty."
    ]);

    exit;
}


// ==========================================
// Prepare JSON
// ==========================================

$data = json_encode([
    "question" => $question
]);


// ==========================================
// Connect to Flask
// ==========================================

$ch = curl_init();

curl_setopt($ch, CURLOPT_URL, "http://127.0.0.1:5000/chat");

curl_setopt($ch, CURLOPT_RETURNTRANSFER, true);

curl_setopt($ch, CURLOPT_POST, true);

curl_setopt($ch, CURLOPT_HTTPHEADER, [
    "Content-Type: application/json",
    "Accept: application/json"
]);

curl_setopt($ch, CURLOPT_POSTFIELDS, $data);

curl_setopt($ch, CURLOPT_CONNECTTIMEOUT, 10);

curl_setopt($ch, CURLOPT_TIMEOUT, 300);


// ==========================================
// Execute
// ==========================================

$response = curl_exec($ch);


// ==========================================
// Get cURL Information
// ==========================================

$curl_error = curl_error($ch);

$curl_errno = curl_errno($ch);

$http_code = curl_getinfo($ch, CURLINFO_HTTP_CODE);

curl_close($ch);


// ==========================================
// cURL Failure
// ==========================================

if ($response === false) {

    echo json_encode([
        "status" => "error",
        "message" => "PHP cURL request failed.",
        "curl_error" => $curl_error,
        "curl_errno" => $curl_errno,
        "http_code" => $http_code
    ]);

    exit;
}


// ==========================================
// Flask HTTP Error
// ==========================================

if ($http_code !== 200) {

    echo json_encode([
        "status" => "error",
        "message" => "Flask returned an HTTP error.",
        "http_code" => $http_code,
        "flask_response" => $response
    ]);

    exit;
}


// ==========================================
// Decode Flask Response
// ==========================================

$result = json_decode($response, true);


// ==========================================
// Invalid JSON
// ==========================================

if ($result === null && json_last_error() !== JSON_ERROR_NONE) {

    echo json_encode([
        "status" => "error",
        "message" => "Flask returned invalid JSON.",
        "json_error" => json_last_error_msg(),
        "raw_response" => $response
    ]);

    exit;
}


// ==========================================
// SUCCESS
// ==========================================

echo json_encode($result);

?>