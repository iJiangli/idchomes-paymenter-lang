# AI 提示词安装教程 · IDC.HOMES 汉化包

把下面整段复制给你的 AI 助手（Claude / ChatGPT / Cursor / DSH 等能读文件、能跑命令的 agent），它会自己完成安装。

> 前提：包已上传到服务器并解压，你知道解压目录和 Paymenter 站点目录的**绝对路径**。先填好方括号里的内容再发。

---

## 提示词（直接复制）

````text
你是运维助手。请在这台服务器上帮我安装 IDC.HOMES 汉化包（适配 Paymenter v1.5.9 / Filament 4）。

这个包只做语言，不含主题。它包含：lang/ 下四套语言文件（en / zh / zh_TW / zh-Jiang），
以及一个后台汉化扩展 extensions/Others/IdcAdminI18n。

## 路径信息
- 汉化包解压目录：[例如 /root/idchomes-lang]
- Paymenter 站点根目录：[例如 /opt/1panel/www/sites/paymenter/index]
- 备份目录：[例如 /root/idchomes-backups]（必须在站点目录之外）

## 部署形态
[二选一，删掉不适用的那行]
- 容器部署：PHP 容器名 [php83-paymenter]，站点在容器内挂载为 [/www/sites/paymenter/index]
- 裸机部署：直接用宿主 php 命令

## 请按顺序做，每步做完告诉我结果再继续

### 第 1 步：预检（只读，不要改任何文件）
1. 确认 [站点根目录]/artisan 存在
2. 确认 [站点根目录]/lang/en 目录存在
3. 确认 python3 --version >= 3.9
4. 确认 [汉化包目录]/install.py 存在

### 第 2 步：预览安装（不写文件）
cd [汉化包解压目录]
python3 install.py --root [站点根目录]

把完整输出贴给我。正常应显示 "PREVIEW: N files to write of M packaged"，
并且明确说 "No database changes. Extension is copied but NOT enabled."

### 第 3 步：正式安装
等我确认后再执行：
mkdir -p [备份目录] && chmod 700 [备份目录]
cd [汉化包解压目录]
python3 install.py --root [站点根目录] --apply --backup [备份目录]

记下输出里的 backup 路径。

### 第 4 步：改属主
容器部署：
cd [站点根目录]
chown -R 1000:1000 lang extensions/Others/IdcAdminI18n storage bootstrap/cache
裸机部署把 1000:1000 换成 PHP 运行用户（通常 www）。
不要 chmod 777。

### 第 5 步：清缓存
容器部署：
docker exec -w [容器内站点目录] [PHP容器名] php artisan config:clear
docker exec -w [容器内站点目录] [PHP容器名] php artisan view:clear
docker exec -w [容器内站点目录] [PHP容器名] php artisan cache:clear
docker exec -w [容器内站点目录] [PHP容器名] php artisan optimize:clear
裸机部署：
cd [站点根目录]
php artisan config:clear && php artisan view:clear && php artisan cache:clear && php artisan optimize:clear

### 第 6 步：启用后台汉化扩展
扩展已经被复制到 extensions/Others/IdcAdminI18n，但没有启用。
重要：不要用 php artisan app:extension:install 注册它 —— 该命令按类名推断路径，
实测会报 "The extension class ... does not exist."。必须走后台页面。
请告诉我：
1. 后台地址（通常是 https://域名/admin）
2. 告诉我登录凭据我自己登，或者你已经有凭据就直接操作
然后按这个路径点：
后台 → Extensions → Available Extensions → 找到 "IDC.Homes Admin i18n"
→ 点 Install → 打开 Enabled 开关 → Save changes
完成后查数据库确认：
docker exec -i [MySQL容器名] mysql -u[DB用户] -p'[DB密码]' [DB名] \
  -e "select id,name,type,enabled from extensions;"
应看到 IdcAdminI18n 那行 enabled=1。

### 第 7 步：配置允许的语言（这一步最容易漏）
前台语言下拉读的是数据库 settings.allowed_languages，不是 config/app.php。
先查当前值：
docker exec -i [MySQL容器名] mysql -u[DB用户] -p'[DB密码]' [DB名] \
  -e "select value from settings where \`key\`='allowed_languages';"
如果里面缺 zh_TW 或 zh-Jiang，问我要不要改，得到同意后执行：
docker exec -i [MySQL容器名] mysql -u[DB用户] -p'[DB密码]' [DB名] \
  -e "update settings set value='[\"en\",\"zh\",\"zh_TW\",\"zh-Jiang\"]' where \`key\`='allowed_languages';"
注意：SQL 里的反引号必须转义（\`），否则 bash 会当成命令替换。
然后重新执行第 5 步的清缓存。

### 第 8 步：设置默认语言
问我要简体还是繁体，然后：
docker exec -i [MySQL容器名] mysql -u[DB用户] -p'[DB密码]' [DB名] \
  -e "update settings set value='zh' where \`key\`='app_language';"
（繁体填 zh_TW，兼容版填 zh-Jiang）
然后重新清缓存。

### 第 9 步：验证
1) 首页语言属性：
curl -sk https://[你的域名]/ | grep -o '<html[^>]*lang="[^"]*"' | head -1
应显示 lang="zh"

2) 裸露翻译键（正常应无输出）：
curl -sk https://[你的域名]/ | grep -oE '(filament-panels::|paymenter::|idcadmin::|general\.[a-z_]{3,}|ticket\.[a-z_]{3,})' | sort -u | head

3) JSON 条目数（应各 640）：
cd [站点根目录]
python3 -c "
import json
for f in ['zh','zh_TW','zh-Jiang']:
    print(f, len(json.load(open('lang/'+f+'.json'))))
"

4) 后台中文（登录后）：
curl -sk -b [cookie] https://[你的域名]/admin | grep -oE '(仪表盘|账单|订单|用户|服务|工单)' | sort -u
应能看到这些中文菜单项。

### 第 10 步：报告
告诉我：
1. 写入文件数
2. 备份路径
3. 首页 lang 属性和 HTTP 状态码
4. 有没有裸露翻译键
5. extensions 表里 IdcAdminI18n 的 enabled 值
6. allowed_languages 现在的完整值

## 约束
- 不要执行 chmod -R 777
- 不要用 php artisan app:extension:install 注册扩展（会失败）
- 不要改数据库业务表（orders / invoices / users / services 等）
- 不要覆盖 vendor/ 或核心 app/ 文件
- 改数据库前必须问我，不要自作主张
- 每一步做完把命令的完整输出贴出来，不要只贴结论
````

---

## 常见追问

**问：「后台已经是中文了，还需要装扩展吗？」**

需要。后台中文主要来自 Paymenter 自带的官方 `lang/zh`，扩展补的是原本不翻译的地方：字段名、按钮、侧栏分组标题、更新页。只装 `lang/` 有 90% 效果，装扩展补最后 10%。

**问：「语言下拉只有「中文」一项，没有繁體中文？」**

`settings.allowed_languages` 里缺 `zh_TW` 和 `zh-Jiang`。让 AI 执行第 7 步。

**问：「AI 用 artisan 装扩展报 class does not exist？」**

这个扩展不能用那个命令注册，必须走后台 Extensions 页面。把这句话告诉它。

**问：「后台某些地方还是英文？」**

正常。Paymenter 后台有大量文案是硬编码在代码里的，不走翻译器，装什么都没用。扩展只处理走 Filament 组件的那部分。

**问：「繁体中文有些词看着别扭？」**

`zh_TW` 是从简体转换的，个别行业术语建议自己校一遍。改 `lang/zh_TW/*.php` 对应键即可，改完清 view 缓存。
