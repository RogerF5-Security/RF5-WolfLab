<?php
/**
 * RF5 WolfLab - Wall of Sheep data API (WiFi Pineapple).
 * Public by default: username in clear, password MASKED, coarse device badge.
 * The full password, MAC, raw User-Agent and hostname are NEVER served here.
 * Pass ?key=<WOLF_OP_KEY> for the operator view (adds hostname, MAC, RSSI, UA)
 * — intended for the operator's own screen, not the projected Wall.
 */
$__wolf_lib = null;
foreach (array('/root/wolflab/lib/sheep.php', __DIR__ . '/../lib/sheep.php') as $__p) {
    if (is_file($__p)) { $__wolf_lib = $__p; break; }
}
if ($__wolf_lib) { require $__wolf_lib; }

header('Content-Type: application/json; charset=utf-8');
header('Cache-Control: no-store');
header('X-Content-Type-Options: nosniff');

if (!function_exists('wolf_recent')) {
    echo json_encode(array('ok' => false, 'error' => 'lib no encontrada', 'recent' => array()));
    exit;
}

$op_key = getenv('WOLF_OP_KEY') ?: '';
$full   = ($op_key !== '' && isset($_GET['key']) && hash_equals($op_key, (string)$_GET['key']));

$rows = wolf_recent(60);
$recent = array();
$count = 0;
foreach ($rows as $r) {
    $count++;
    $item = array(
        'seq'      => isset($r['seq']) ? (int)$r['seq'] : 0,
        'alias'    => 'Oveja ' . str_pad((string)(isset($r['seq']) ? $r['seq'] : 0), 3, '0', STR_PAD_LEFT),
        'source'   => isset($r['source']) ? $r['source'] : 'portal',
        'site'     => isset($r['site']) ? $r['site'] : '',
        'ssid'     => isset($r['ssid']) ? $r['ssid'] : '',
        'username' => isset($r['username']) ? $r['username'] : '',
        'secret'   => wolf_mask(isset($r['password']) ? $r['password'] : ''),
        'device'   => wolf_device_badge(isset($r['ua']) ? $r['ua'] : '', isset($r['lang']) ? $r['lang'] : ''),
    );
    if ($full) {
        $item['password'] = isset($r['password']) ? $r['password'] : '';
        $item['hostname'] = isset($r['hostname']) ? $r['hostname'] : '';
        $item['mac']      = isset($r['mac']) ? $r['mac'] : '';
        $item['mac_random'] = !empty($r['mac_random']);
        $item['ua']       = isset($r['ua']) ? $r['ua'] : '';
        $item['ip']       = isset($r['ip']) ? $r['ip'] : '';
    }
    $recent[] = $item;
}

echo json_encode(array(
    'ok'     => true,
    'total'  => $count,
    'full'   => $full,
    'recent' => $recent,
), JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES);
