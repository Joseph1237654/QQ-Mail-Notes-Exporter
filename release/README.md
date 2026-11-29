# QQNoteExporter 0.1.6

本目录包含可分发安装包、便携版、自签名公钥证书和 SHA256 校验值。源代码位于仓库
根目录，本目录不包含任何用户笔记、导出 DOCX、浏览器配置或日志。

## 0.1.6 更新

- 修复持久化浏览器配置复用旧 `sid` 后无法切换 QQ 邮箱账号的问题。
- 桌面版账户区域新增“切换账号”，会先清除 QQ 邮箱 Cookie 和站点存储，再打开登录页。
- 命令行新增 `qq-notebook-export login --switch-account`，用于显式切换账号。
- 普通登录仍会复用有效会话，不会因本次修复要求重复登录。
- 补充账号切换流程的桌面端、浏览器端、工作线程和命令行测试。

## 文件

- `QQNoteExporter-Setup-0.1.6.exe`：Windows 安装程序。
- `QQNoteExporter-Portable-0.1.6.zip`：解压后双击
  `QQNoteExporter.exe` 运行。
- `QQNotebookExporter-LocalSigning.cer`：用于验证发布文件签名的自签名公钥证书。
- `SHA256SUMS.txt`：发布文件校验值。

## 签名说明

主程序和安装程序已使用 `CN=QQ Notebook Exporter Local Signing` 完成 Authenticode
签名并添加时间戳。该证书是本地自签名证书，不是 CA 颁发的受信任代码签名证书，因此
Windows SmartScreen 仍可能显示“未知发布者”。

在其他机器上，可以手动将 `QQNotebookExporter-LocalSigning.cer` 导入“受信任的发布者”
后验证签名。导入自签名证书会改变本机信任设置，应由使用者自行决定。

查看签名状态：

```powershell
Get-AuthenticodeSignature .\QQNoteExporter-Setup-0.1.6.exe |
    Format-List Status, StatusMessage, SignerCertificate, TimeStamperCertificate
```

校验 SHA256：

```powershell
Get-FileHash .\QQNoteExporter-Setup-0.1.6.exe -Algorithm SHA256
Get-FileHash .\QQNoteExporter-Portable-0.1.6.zip -Algorithm SHA256
```

## 隐私边界

发布内容只包含程序代码、运行时依赖和图标资源。构建与发布检查会拒绝
`exports/`、`browser-profile`、DOCX、PDF、日志、Cookie、SQLite 数据库和本机隐私路径
标记。
