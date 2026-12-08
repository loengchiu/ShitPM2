@echo off
setlocal EnableExtensions
chcp 65001 >nul
title 原型工具
cd /d "%~dp0"

set "CF_PROJECT="

:menu
cls
echo.
echo  ============================================
echo   原型工具
echo   当前项目：%CD%
echo  ============================================
echo.
echo    1. 本地预览
echo    2. 上传到 Cloudflare
echo    0. 退出
echo.
set "choice="
set /p "choice=请选择操作后按回车："
if "%choice%"=="1" goto preview
if "%choice%"=="2" goto upload
if "%choice%"=="0" exit /b 0
goto menu

:checknode
where node >nul 2>nul
if errorlevel 1 (
  echo [错误] 未检测到 Node.js，请先安装 Node.js 后重试。
  pause
  exit /b 1
)
if not exist "index.html" (
  echo [错误] 当前目录缺少 index.html，请确认原型目录完整。
  pause
  exit /b 1
)
if /i not "%CD%\"=="%~dp0" (
  echo [错误] 当前目录与脚本所在目录不一致，已停止。
  pause
  exit /b 1
)
exit /b 0

:preview
call :checknode
if errorlevel 1 goto menu
echo 正在启动本地预览服务（关闭本窗口即可停止）...
node -e "const http=require('http'),fs=require('fs'),path=require('path'),cp=require('child_process');const root=process.cwd();const mime={'.html':'text/html; charset=utf-8','.js':'application/javascript; charset=utf-8','.mjs':'application/javascript; charset=utf-8','.css':'text/css; charset=utf-8','.md':'text/markdown; charset=utf-8','.json':'application/json; charset=utf-8','.svg':'image/svg+xml','.png':'image/png','.jpg':'image/jpeg','.ico':'image/x-icon','.woff2':'font/woff2'};const srv=http.createServer((req,res)=>{const u=new URL(req.url,'http://127.0.0.1');let p=decodeURIComponent(u.pathname);if(p==='/')p='/index.html';const f=path.resolve(root,'.'+p);if(!f.startsWith(root)){res.writeHead(403);return res.end('Forbidden');}if(p==='/mark/notes.md'&&!fs.existsSync(f)){res.writeHead(204,{'Cache-Control':'no-store'});return res.end();}if(!fs.existsSync(f)||fs.statSync(f).isDirectory()){res.writeHead(404);return res.end('Not Found');}res.writeHead(200,{'Content-Type':mime[path.extname(f)]||'application/octet-stream','Cache-Control':'no-store'});fs.createReadStream(f).pipe(res);});let port=4173;function listen(){srv.listen(port,'127.0.0.1',()=>{const url='http://127.0.0.1:'+port+'/';console.log('本地预览已启动：'+url);cp.exec('start \"\" \"'+url+'\"');});}srv.on('error',e=>{if(e.code==='EADDRINUSE'){port++;listen();}else{console.error(e);process.exit(1);}});listen();"
echo.
echo 本地预览已停止，按任意键返回菜单。
pause >nul
goto menu

:upload
call :checknode
if errorlevel 1 goto menu
if not exist "wrangler.toml" (
  echo [提示] 尚未配置 Cloudflare 项目（缺少 wrangler.toml）。
  echo        请让 AI 完成配置后重试；本工具不会要求你手动输入部署命令。
  pause
  goto menu
)
set "CF_PROJECT="
for /f "tokens=2 delims==" %%i in ('findstr /i /b "name" wrangler.toml') do set "CF_PROJECT=%%i"
set "CF_PROJECT=%CF_PROJECT:"=%"
set "CF_PROJECT=%CF_PROJECT: =%"
if "%CF_PROJECT%"=="" (
  echo [错误] wrangler.toml 未配置 name，请让 AI 重新配置。
  pause
  goto menu
)
echo 将上传当前原型到 Cloudflare Pages 项目：%CF_PROJECT%
set "confirm="
set /p "confirm=确认上传请输入 Y 后回车（其他任意键取消）："
if /i not "%confirm%"=="Y" (
  echo 已取消上传。
  pause
  goto menu
)
echo 正在整理待上传网页文件...
robocopy "." ".pages-upload" /MIR /NFL /NDL /NJH /NJS /XF "原型工具.bat" "README.md" "wrangler.toml" ".gitignore" "notes.todo.md" /XD ".pages-upload" ".git" ".playwright-cli" >nul
if errorlevel 8 (
  echo [错误] 准备上传目录失败，请检查文件占用或权限后重试。
  pause
  goto menu
)
echo 正在上传：首次使用会自动打开浏览器完成 Cloudflare 授权，请在弹出页面允许后回到本窗口...
call npx --yes wrangler pages deploy ".pages-upload"
if errorlevel 1 (
  echo.
  echo [错误] 上传失败（暂存目录 .pages-upload 已保留供排查）。常见原因：
  echo   1^) 未登录 Cloudflare：wrangler 会自动打开浏览器授权；若未弹出，请把上方错误信息转交 AI。
  echo   2^) 网络无法访问 Cloudflare：确认公司网络能打开 https://dash.cloudflare.com
  echo   3^) 项目名冲突：修改 wrangler.toml 里的 name 后重试。
  pause
  goto menu
)
if exist ".pages-upload" rmdir /s /q ".pages-upload"
echo.
echo 上传完成。
echo.
echo ── 访问/分享地址 ──────────────────────────────
echo   请用「生产域名」（固定、公司网络已放行）：
echo     https://%CF_PROJECT%.pages.dev
echo   部署日志末尾打印的 hash 子域每次部署都会变化，不要用作分享地址。
echo ───────────────────────────────────────────────
pause
goto menu
