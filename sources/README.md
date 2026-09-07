# 網站來源片段

此目錄由提交 `4b64d4ca4151a9615f4c18c1bf3915c1029a0c3a` 的既有網站拆出，讓新環境可重建相同成品。這是網站摘要的來源，不代表已取得或重新驗證原始 PDF。

- `site/head.html`：共用 head 前段，後接建置器的共用 CSS。
- `site/tc_p1.html`、`tc_p2.html`、`tc_p3.html`：台中三個期別內容。
- `site/tc_nav*.html`：對應期別目錄。
- `site/hh_main.html`、`hh_nav.html`：協和內容與目錄。
- `site/dl_main.html`、`dl_nav.html`：大林內容與目錄。
- `site/hsingta.html`、`tunghsiao.html`：興達與通霄完整子頁，也供整合站擷取內文。

台中／協和／大林片段的 ID 已包含原有前綴，修改連結時須保持一致。摘要更新後執行 `python scripts/build_site.py`，將來源與重建成品一起提交。
