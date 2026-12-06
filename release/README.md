# QQNoteExporter 0.1.7

安装包和便携版作为 GitHub Release 附件分发，仓库内保留发布说明、自签名公钥证书和
SHA256 校验值。发布内容不包含任何用户笔记、导出 DOCX、浏览器配置或日志。

## 0.1.7 更新

- 修复图片 DPI 为 0 或异常值时，Word 图片尺寸计算除零导致整条笔记失败的问题。
- WebP、AVIF 等浏览器常见但 Word 库不直接支持的图片会自动转换为 PNG 或 JPEG。
- 图片已下载但无法写入 Word 时，会继续尝试 `data-original`、`src` 等备用地址。
- Word 写入失败信息会保留底层异常，便于定位具体图片或文件问题。
- Word 原生支持的图片仍按原始字节嵌入，不重新压缩。
- 保留 0.1.6 的账号切换、双语界面、自定义安装目录和图片 EXIF 修复。

## 文件

- GitHub Release 中的 `QQNoteExporter-Setup-0.1.7.exe`：Windows 安装程序。
- GitHub Release 中的 `QQNoteExporter-Portable-0.1.7.zip`：解压后双击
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
Get-AuthenticodeSignature .\QQNoteExporter-Setup-0.1.7.exe |
    Format-List Status, StatusMessage, SignerCertificate, TimeStamperCertificate
```

校验 SHA256：

```powershell
Get-FileHash .\QQNoteExporter-Setup-0.1.7.exe -Algorithm SHA256
Get-FileHash .\QQNoteExporter-Portable-0.1.7.zip -Algorithm SHA256
```

## 隐私边界

发布内容只包含程序代码、运行时依赖和图标资源。构建与发布检查会拒绝
`exports/`、`browser-profile`、DOCX、PDF、日志、Cookie、SQLite 数据库和本机隐私路径
标记。
