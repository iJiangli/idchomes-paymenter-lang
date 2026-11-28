# IDC.HOMES 汉化包 · Paymenter 1.5.9

Paymenter 的中英简繁四套语言文件 + 一个后台汉化扩展。**不含主题**——纯语言层，可以和任何主题搭配。

适配 Paymenter v1.5.9 / Filament 4。

---

## 一、这个包里有什么

| 目录 / 文件 | 作用 |
|---|---|
| `lang/en/` | 英文，28 个 PHP 文件（官方原版 + 13 个 IDCHOMES 新增的 `idc*` 命名空间） |
| `lang/zh/` | 简体中文，28 个 PHP 文件 |
| `lang/zh_TW/` | 繁体中文，28 个 PHP 文件 |
| `lang/zh-Jiang/` | 简体兼容版（个别术语不同），28 个 PHP 文件 |
| `lang/zh.json` / `zh_TW.json` / `zh-Jiang.json` | Filament 后台用，各 640 条字面量翻译 |
| `extensions/Others/IdcAdminI18n/` | 后台汉化扩展：让 Filament 的字段名、按钮、菜单、标题、侧栏走翻译器 |
| `install.py` | 安装器（默认预览，`--apply` 才写盘，自带备份与回滚） |
| `restore.py` | 回滚器 |
| `LICENSE` | 许可 |

---

## 二、四套语言的区别

| 代码 | 名称 | 说明 |
|---|---|---|
| `en` | English | 官方原版 + IDCHOMES 补充键 |
| `zh` | 中文（简体） | 由官方繁体经 OpenCC 转换 + 人工润色，**大陆用语** |
| `zh_TW` | 繁體中文 | 台湾用语，`帳戶` / `欄位` / `儲值` 等 |
| `zh-Jiang` | 简体中文（兼容） | 简体基础上个别术语不同，用于兼容历史站点 |

四套的键完全对齐（28 文件逐一对应），占位符（`:name` / `:date` / `:product`）全部一致。

---

## 三、环境要求

- Paymenter **v1.5.9**（扩展针对 Filament 4 的视图，其他版本需人工核对）
- PHP **8.3+**
- Python **3.9+**（仅安装/回滚需要，无第三方依赖）

---

## 四、安装（3 步）

### 1. 上传并解压

```bash
cd /root
mkdir -p idchomes-lang && cd idchomes-lang
python3 -m zipfile -e ../IDCHOMES-lang-zh-v1.0.0.zip .
ls    # 应该能看到 install.py
```

> 优先用 `python3 -m zipfile -e`。老版本 `unzip`（Debian 的 Info-ZIP 6.00）不支持 `-O` 参数，遇到非 ASCII 文件名会解成乱码；本包文件名已全部是 ASCII，但用 python 解压最稳。

### 2. 预览（不写任何文件）

```bash
python3 install.py --root /opt/1panel/www/sites/paymenter/index
```

输出形如：

```
PREVIEW: 126 files to write of 126 packaged
  lang/zh/account.php
  extensions/Others/IdcAdminI18n/IdcAdminI18n.php
  ...

No database changes. Extension is copied but NOT enabled.
```

只列出**内容有差异**的文件。已经是同样内容的不重复写。

### 3. 执行安装

```bash
mkdir -p /root/idchomes-backups && chmod 700 /root/idchomes-backups
python3 install.py --root /opt/1panel/www/sites/paymenter/index \
  --apply --backup /root/idchomes-backups
```

输出 `FILES_INSTALLED; backup: /root/idchomes-backups/idchomes-lang-20261128-...`

> `--backup` 必须在**站点目录之外**，否则安装器拒绝执行。

---

## 五、安装后必做

### 1. 改文件属主

```bash
cd /opt/1panel/www/sites/paymenter/index
chown -R 1000:1000 lang extensions/Others/IdcAdminI18n storage bootstrap/cache
```

> 1Panel / 宝塔通常是 `www` 或 `1000:1000`。容器部署用容器内的 UID。**不要 `chmod -R 777`。**

### 2. 清缓存

```bash
# 容器部署（1Panel）
docker exec -w /www/sites/paymenter/index php83-paymenter php artisan config:clear
docker exec -w /www/sites/paymenter/index php83-paymenter php artisan view:clear
docker exec -w /www/sites/paymenter/index php83-paymenter php artisan cache:clear
docker exec -w /www/sites/paymenter/index php83-paymenter php artisan optimize:clear

# 裸机部署
php artisan config:clear && php artisan view:clear && php artisan cache:clear && php artisan optimize:clear
```

### 3. 在后台启用汉化扩展

扩展已经被复制到 `extensions/Others/IdcAdminI18n`，但**没有启用**。手动开：

`后台 → Extensions → Available Extensions` → 找到 `IDC.Homes Admin i18n` → **Install** → 打开 **Enabled** 开关 → **Save changes**

> 注意：**不要**用 `php artisan app:extension:install` 注册这个扩展。该命令按类名推断路径，实测会报 `The extension class ... does not exist.`，必须走后台页面。

### 4. 配置允许的语言

`后台 → 设置 → 允许的语言`：勾上 `en`、`zh`、`zh_TW`、`zh-Jiang`，默认语言选简体或繁体。

> ⚠️ 前台语言下拉读的是数据库 `settings.allowed_languages`，**不是** `config/app.php`。如果下拉里只看到「中文」一项、看不到「繁體中文」和「简体中文（兼容）」，就是这一项没配全。命令行改法：
>
> ```bash
> docker exec -i 1Panel-mysql-UiKM mysql -upaymenter -p'你的DB密码' paymenter \
>   -e "update settings set value='[\"en\",\"zh\",\"zh_TW\",\"zh-Jiang\"]' where \`key\`='allowed_languages';"
> ```
>
> 反引号必须转义，否则会被 bash 当成命令替换。DB 密码在站点 `.env` 的 `DB_PASSWORD=`。

### 5. 设置默认语言

`后台 → 设置 → 默认语言`，或命令行：

```bash
docker exec -i 1Panel-mysql-UiKM mysql -upaymenter -p'密码' paymenter \
  -e "update settings set value='zh' where \`key\`='app_language';"
```

---

## 六、验证装对了

```bash
# 中文首页：应 200 且 <html lang="zh"
curl -sk https://你的域名/ | grep -o '<html[^>]*lang="[^"]*"' | head -1

# 有没有裸露的翻译键（正常应无输出）
curl -sk https://你的域名/ | grep -oE '(filament-panels::|paymenter::|idcadmin::|general\.[a-z_]{3,}|ticket\.[a-z_]{3,})' | sort -u | head

# JSON 条目数（应各 640）
python3 -c "
import json
for f in ['zh','zh_TW','zh-Jiang']:
    print(f, len(json.load(open('lang/'+f+'.json'))))
"
```

后台也看一眼：`后台 → 仪表盘` 侧栏应是「仪表盘 / 账单 / 订单 / 用户 / 服务 / 配置项 / 支付网关 / 工单」。

---

## 七、回滚

```bash
# 先预览
python3 restore.py --root /opt/1panel/www/sites/paymenter/index \
  --backup /root/idchomes-backups/idchomes-lang-20261128-xxxxx

# 确认后执行
python3 restore.py --root /opt/1panel/www/sites/paymenter/index \
  --backup /root/idchomes-backups/idchomes-lang-20261128-xxxxx --apply
```

回滚只恢复安装时被覆盖的文件、删掉安装时新建的文件。数据库里的 `app_language` / `allowed_languages` 要自己改回去；扩展的启用状态在后台关掉即可。

---

## 八、这一版修了什么

相对之前的版本，修复了 10 类实际会出问题的地方：

1. **三套中文补 `product.not_available`** — 货币不匹配时的错误提示原本回退成英文
2. **三套中文 `account.expires` 补回 `:date`** — 原本付款方式的「有效期至」后面不显示日期
3. **`dashboard.welcome_back` 的 `{name}` 改为 `:name`** — 原本花括号不会被替换
4. **`validation.after_or_equal` / `before_or_equal` 去掉重复 `:date`** — 原本一句话里出现两次日期
5. **补 `auth.oauth.unverified_google_account`** — `en` 原本也缺，会显示裸键
6. **补上游本身缺的 6 个键** — `amount_placeholder` / `invalid_payment_gateway` / `no_payment_gateways_available` / `select_plan` / `apply_credit_and_continue` / `unverified_google_account`
7. **三套中文 JSON 各补 24 条** — 真实的界面字符串（`Copied to clipboard` / `Mark as read` / `Unauthorized` 等），从 616 条补到 640 条
8. **`en` 补齐缺失键** — 英文模式下不再出现裸键

实测：zh / zh_TW / zh-Jiang / en 四种语言首页与登录页均 HTTP 200，中文侧 CJK 41 行、英文侧 0 行，全部 0 裸露翻译键。

---

## 九、关于汉化扩展的真实作用

这里说清楚，免得期待落空：

- **后台的中文主要来自 Paymenter 自带的官方 `lang/zh`**，不是这个扩展。
- 扩展的实际作用是：把 Filament 的 `Field` / `Column` / `Action` / `Tab` 加上 `translateLabel()`，把 `NavigationItem` 的 label 包一层翻译，并覆盖 4 个 Filament blade（标题、header、侧栏分组、更新页）。
- **关掉这个扩展，后台依然是中文**，只是字段名和部分按钮会回到英文。
- 打开后能补上「更新页」「侧栏分组标题」这些原本不翻译的地方。

所以：想要后台完全中文化，`lang/` 和扩展**都要装**；只装 `lang/` 也有 90% 的效果。

---

## 十、已知限制

- `zh`（简体）是从官方繁体经 OpenCC 转换 + 人工润色，不是原生简体翻译；个别业务术语（尤其 IDC 行业词）建议按自己习惯再校一遍。
- 后台汉化覆盖率不完整：Paymenter 后台大量文案本身是英文硬编码在代码里，不走翻译器，这部分装什么都没用。
- 扩展覆盖 3 个 Filament 视图（`header/index`、`sidebar/group`、`layout/base`）加 1 个后台更新页，基于 Filament 4 当前版本。升级 Paymenter / Filament 后需要重新核对，包里有 `extensions/Others/IdcAdminI18n/tests/check-upstream.php` 可以做只读检查：

  ```bash
  php extensions/Others/IdcAdminI18n/tests/check-upstream.php /path/to/paymenter
  ```

  出现 `REVIEW_REQUIRED` 就说明上游视图变了，需要重新移植。
- 安装器不碰数据库、不改核心文件、不改业务逻辑。

---

## 十一、许可

见 `LICENSE`。
