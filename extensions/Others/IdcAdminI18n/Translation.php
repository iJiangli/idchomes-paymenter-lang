<?php
namespace Paymenter\Extensions\Others\IdcAdminI18n;

final class Translation
{
    /** PHP group files can return arrays: a display label must remain a string. */
    public static function text(mixed $value): mixed
    {
        if (!is_string($value) || $value==='') return $value;
        $translated=__($value);
        return is_string($translated)?$translated:$value;
    }
}
