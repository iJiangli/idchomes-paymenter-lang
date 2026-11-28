# IDC.HOMES 汉化包 · Paymenter 1.5.9

Paymenter 的中英简繁四套语言文件 + 一个后台汉化扩展。**不含主题**——纯语言层，可以和任何主题搭配。

适配 Paymenter v1.5.9 / Filament 4 / PHP 8.3+。

## 文档

| 文档 | 给谁看 |
|---|---|
| [USAGE.md](USAGE.md) | 人，手工安装。含完整命令、验证方法、回滚、排错 |
| [AI-INSTALL.md](AI-INSTALL.md) | 让 AI 助手替你装。复制一段提示词给 agent 即可 |

## 快速开始

```bash
# 预览，不写任何文件
python3 install.py --root /path/to/paymenter

# 确认后执行
mkdir -p /root/idchomes-backups && chmod 700 /root/idchomes-backups
python3 install.py --root /path/to/paymenter --apply --backup /root/idchomes-backups
```

装完必须做的三件事（漏了等于没装）：

```bash
chown -R 1000:1000 lang extensions/Others/IdcAdminI18n storage bootstrap/cache
php artisan config:clear && php artisan view:clear && php artisan cache:clear && php artisan optimize:clear
# 然后后台 → Extensions → 启用 IDC.Homes Admin i18n
# 再后台 → 设置 → 允许的语言 勾上 zh / zh_TW / zh-Jiang
```

> ⚠️ 语言下拉读的是数据库 `settings.allowed_languages`，**不是** `config/app.php`。只改配置文件不会让「繁體中文」出现在下拉里。

## 包含内容

- `lang/en/` `lang/zh/` `lang/zh_TW/` `lang/zh-Jiang/` — 各 28 个 PHP 文件，键完全对齐
- `lang/zh.json` `zh_TW.json` `zh-Jiang.json` — Filament 后台字面量翻译，各 640 条
- `extensions/Others/IdcAdminI18n/` — 后台汉化扩展（Filament 4 显示层钩子 + 4 个视图覆盖）
- `install.py` / `restore.py` — 安装与回滚（默认预览，`--apply` 才写盘，自带备份）
- `LICENSE`

## 四套语言

| 代码 | 名称 | 说明 |
|---|---|---|
| `en` | English | 官方原版 + IDCHOMES 补充键 |
| `zh` | 中文（简体） | 由官方繁体经 OpenCC 转换 + 人工润色，大陆用语 |
| `zh_TW` | 繁體中文 | 台湾用语（`帳戶` / `欄位` / `儲值`） |
| `zh-Jiang` | 简体中文（兼容） | 简体基础上个别术语不同，兼容历史站点 |

## 这一版修了什么

1. 三套中文补 `product.not_available` — 货币不匹配时的错误提示原本回退英文
2. 三套中文 `account.expires` 补回 `:date` — 原本「有效期至」后面不显示日期
3. `dashboard.welcome_back` 的 `{name}` 改为 Laravel 认的 `:name`
4. `validation.after_or_equal` / `before_or_equal` 去掉重复 `:date`
5. 补 `auth.oauth.unverified_google_account` — `en` 原本也缺，会显示裸键
6. 补上游本身缺的 6 个键（`amount_placeholder` / `invalid_payment_gateway` / `no_payment_gateways_available` / `select_plan` / `apply_credit_and_continue` / `unverified_google_account`）
7. 三套中文 JSON 各补 24 条真实界面字符串，616 → 640 条

实测：zh / zh_TW / zh-Jiang / en 四种语言首页与登录页均 HTTP 200，中文侧 CJK 41 行、英文侧 0 行，全部 0 裸露翻译键。

## 汉化扩展的真实作用（别期待落空）

- 后台的中文**主要来自 Paymenter 自带的官方 `lang/zh`**，不是这个扩展
- 扩展补的是：Filament 的 `Field` / `Column` / `Action` / `Tab` 加 `translateLabel()`、`NavigationItem` 的 label 包翻译、覆盖 4 个 blade（标题 / header / 侧栏分组 / 更新页）
- **关掉扩展后台依然是中文**，只是字段名和部分按钮回英文
- 所以：只装 `lang/` 有 90% 效果，装扩展补最后 10%

## 验证

```bash
# 首页语言属性，应为 lang="zh"
curl -sk https://your-domain/ | grep -o '<html[^>]*lang="[^"]*"' | head -1

# 裸露翻译键，正常应无输出
curl -sk https://your-domain/ | grep -oE '(filament-panels::|paymenter::|idcadmin::|general\.[a-z_]{3,})' | sort -u | head
```

## 回滚

```bash
python3 restore.py --root /path/to/paymenter --backup /root/idchomes-backups/idchomes-lang-20261128-xxxxx
# 确认后加 --apply
```

## 已知限制

- `zh` 是机翻 + 人工润色，不是原生简体翻译；IDC 行业术语建议按自己习惯再校
- 后台汉化覆盖率不完整：Paymenter 后台大量文案硬编码在代码里，不走翻译器
- 扩展覆盖的 Filament blade 基于当前版本；升级后用 `php extensions/Others/IdcAdminI18n/tests/check-upstream.php /path/to/paymenter` 做只读检查，出现 `REVIEW_REQUIRED` 就需重新移植

## 许可

见 [LICENSE](LICENSE)。
