<?php
/**
 * RF5 WolfLab - Evil Portal landing page (WiFi Pineapple Mark VII).
 * The believable "free Wi-Fi sign-in" the visitor sees. Credentials POST to
 * capture.php, which logs and shows the educational page. Looks ordinary on
 * purpose: the aggressive reveal lives on the projected Wall of Sheep.
 */
$ssid = getenv('WOLF_SSID') ?: 'WiFi Gratis';
?><!doctype html><html lang="es"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Acceso Wi-Fi</title><link rel="stylesheet" href="assets/style.css">
</head><body class="portal-body"><main class="portal-card">
<div class="portal-logo">📶</div>
<h1>Acceso Wi-Fi</h1>
<p>Iniciá sesión para usar el Wi-Fi gratis de <b><?php echo htmlspecialchars($ssid, ENT_QUOTES, 'UTF-8'); ?></b>.</p>
<form action="capture.php" method="post" autocomplete="off">
  <label for="username">Usuario o correo</label>
  <input id="username" name="username" required maxlength="64" placeholder="usuario@correo.com" autocomplete="off">
  <label for="password">Contraseña</label>
  <input id="password" name="password" type="password" required maxlength="64" placeholder="Tu contraseña" autocomplete="off">
  <input type="hidden" name="ssid" value="<?php echo htmlspecialchars($ssid, ENT_QUOTES, 'UTF-8'); ?>">
  <button type="submit">Conectar</button>
  <p class="portal-note">Conexión HTTP sin cifrar.</p>
</form>
</main></body></html>
