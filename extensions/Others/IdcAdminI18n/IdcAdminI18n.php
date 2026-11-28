<?php
namespace Paymenter\Extensions\Others\IdcAdminI18n;

use App\Attributes\ExtensionMeta;
use App\Classes\Extension\Extension;
use Filament\Actions\Action;
use Filament\Forms\Components\Field;
use Filament\Navigation\NavigationItem;
use Filament\Schemas\Components\Tabs\Tab;
use Filament\Tables\Columns\Column;
use Illuminate\Foundation\Events\LocaleUpdated;
use Illuminate\Support\Facades\Event;
use Illuminate\Support\Facades\View;

#[ExtensionMeta('IDC.Homes Admin i18n', 'Presentation-only localization adapter for Paymenter 1.5.9 / Filament 4.', '0.1.0', 'IDC.Homes')]
final class IdcAdminI18n extends Extension
{
    public function boot(): void
    {
        require_once __DIR__.'/Translation.php';
        if (app()->bound('idchomes.admin-i18n')) return;
        app()->instance('idchomes.admin-i18n', true);
        app('translator')->addNamespace('idcadmin',__DIR__.'/lang');

        $locales=config('app.available_locales', []);
        foreach (['zh-Jiang'=>'简体中文（Jiang）','zh_TW'=>'繁體中文'] as $code=>$name) {
            if (is_dir(lang_path($code))) $locales[$code]=$name;
        }
        config(['app.available_locales'=>$locales]);
        // A configured default must be selectable. Other excluded languages stay excluded.
        $default=config('app.locale');$allowed=config('settings.allowed_languages', []);
        if (is_array($allowed) && isset($locales[$default]) && !in_array($default,$allowed,true)) {
            // Paymenter can store a Collection here. A nested Config::set would replace
            // that Collection with an empty array and discard currency/theme settings.
            $settings=config('settings',[]);
            if ($settings instanceof \Illuminate\Support\Collection) $settings=$settings->all();
            if (is_array($settings)) {
                $settings['allowed_languages']=[...$allowed,$default];
                config(['settings'=>$settings]);
            }
        }

        $fallback=config('app.fallback_locale','en');
        $applyFallback=static fn(string $locale)=>app('translator')->setFallback($locale==='zh-Jiang'?'zh':$fallback);
        $applyFallback(app()->getLocale());
        Event::listen(LocaleUpdated::class,static fn(LocaleUpdated $event)=>$applyFallback($event->locale));

        // Filament evaluates these flags at render time, after the native locale is selected.
        Field::configureUsing(static fn(Field $field)=>$field->translateLabel());
        Column::configureUsing(static fn(Column $column)=>$column->translateLabel());
        Action::configureUsing(static fn(Action $action)=>$action->translateLabel());
        Tab::configureUsing(static fn(Tab $tab)=>$tab->translateLabel());
        NavigationItem::configureUsing(static function(NavigationItem $item):void {
            // Preserve the original label closure; do not recursively call getLabel from itself.
            $property=new \ReflectionProperty($item,'label');
            if (!$property->isInitialized($item)) return;
            $raw=$property->getValue($item);
            $item->label(static fn()=>Translation::text($raw instanceof \Closure?$item->evaluate($raw):$raw));
        });
        View::getFinder()->prependLocation(__DIR__.'/views');
        View::prependNamespace('filament-panels',__DIR__.'/views/vendor/filament-panels');
    }
}
