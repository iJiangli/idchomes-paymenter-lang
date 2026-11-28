<?php
// Read-only compatibility check. Never runs an upgrade or changes vendor files.
$root=isset($argv[1])?realpath($argv[1]):false;
if (!$root) {fwrite(STDERR,"Usage: php tests/check-upstream.php /path/to/paymenter\n");exit(2);}
$entries=json_decode(file_get_contents(dirname(__DIR__).'/upstream-views.json'),true,512,JSON_THROW_ON_ERROR);
$ok=true;
foreach ($entries as $entry) {
    $file=$root.'/'.$entry['vendor_path'];
    $match=is_file($file)&&hash_equals($entry['original_sha256'],hash_file('sha256',$file));
    echo ($match?'MATCH ':'REVIEW_REQUIRED ').$entry['vendor_path']."\n";
    $ok=$ok&&$match;
}
exit($ok?0:1);
