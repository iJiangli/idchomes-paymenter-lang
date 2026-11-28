<?php
require '/www/wwwroot/paymenter.jiang.li/vendor/autoload.php';
$app=require '/www/wwwroot/paymenter.jiang.li/bootstrap/app.php';
$app->make(Illuminate\Contracts\Console\Kernel::class)->bootstrap();
$beforeSettings=config('settings');
$beforeSettings=$beforeSettings instanceof Illuminate\Support\Collection?$beforeSettings->all():$beforeSettings;
if (!class_exists(Paymenter\Extensions\Others\IdcAdminI18n\IdcAdminI18n::class,false)) require dirname(__DIR__).'/IdcAdminI18n.php';
if (!$app->bound('idchomes.admin-i18n')) (new Paymenter\Extensions\Others\IdcAdminI18n\IdcAdminI18n)->boot();
foreach ($beforeSettings as $key=>$value) {
    if ($key!=='allowed_languages' && config('settings.'.$key)!==$value) throw new RuntimeException('Unrelated setting lost: '.$key);
}
use Filament\Forms\Components\Select;
use Filament\Actions\Action;
use Filament\Schemas\Components\Tabs\Tab;
use Filament\Navigation\NavigationItem;
use Paymenter\Extensions\Others\IdcAdminI18n\Translation;
$out=[];
foreach (['zh-Jiang','en','zh'] as $locale) {
    $app->setLocale($locale);
    $expected=$locale==='en'?'Default Language':'默认语言';
    $select=Select::make('app_language')->label('Default Language')->options(['example'=>'Customer supplied content']);
    if ($select->getLabel()!==$expected) throw new RuntimeException('Field locale mismatch: '.$locale);
    if ($select->getOptions()!==['example'=>'Customer supplied content']) throw new RuntimeException('Data options translated');
    $allowed=Select::make('allowed_languages')->label('Allowed Languages')->getLabel();
    $nav=NavigationItem::make('Settings')->getLabel();
    $action=Action::make('checkUpdates')->label('Check for updates')->getLabel();
    $tab=Tab::make('General')->label('General')->getLabel();
    if ($nav!==($locale==='en'?'Settings':'设置')) throw new RuntimeException('Navigation locale mismatch');
    if ($action!==($locale==='en'?'Check for updates':'检查更新')) throw new RuntimeException('Action locale mismatch');
    if (!is_string(Translation::text('account'))) throw new RuntimeException('PHP array leaked to label');
    $headerPath=app('view')->getFinder()->find('filament-panels::components.header.index');
    if (!str_starts_with($headerPath,dirname(__DIR__).'/views/')) throw new RuntimeException('Header override not resolved');
    $out[$locale]=['default_language'=>$select->getLabel(),'allowed_languages'=>$allowed,'navigation'=>$nav,'action'=>$action,'tab'=>$tab,'fallback'=>app('translator')->getFallback()];
}
if (!isset(config('app.available_locales')['zh-Jiang']) || !in_array(config('app.locale'),config('settings.allowed_languages'),true)) throw new RuntimeException('Default locale registration missing');
echo json_encode($out,JSON_PRETTY_PRINT)."\nADMIN_I18N_PRESENTATION_SWITCH_AND_DATA_PRESERVATION_OK\n";
