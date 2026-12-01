# sway-dotfiles

Ubuntu 24.04 (Wayland) 下的 **Sway + Kitty + Waybar + Bash + LibreWolf** 個人桌面設定備份，整體採用**霧面深紫 × 高對比賽博紫（Matte Cyber-Purple）**配色。

## 目錄結構

```text
sway-dotfiles/
├── bash/
│   └── .bashrc                 # Bash 設定與賽博紫提示字元 (__cyber_prompt)
├── kitty/
│   └── kitty.conf              # Kitty 終端機外觀、Maple Mono NF TC 字體與紫色主題
├── librewolf/
│   ├── user.js                 # LibreWolf 偏好設定 (開啟 CSS、左側垂直分頁、緊湊暗色)
│   └── chrome/
│       ├── userChrome.css      # 終端機賽博紫毛玻璃介面與左側垂直分頁樣式
│       └── userContent.css     # about:home / about:newtab / about:* 內部頁面樣式
├── sway/
│   └── config                  # Sway 視窗管理、快捷鍵、觸控板手勢、紫框與間距
├── waybar/
│   ├── config                  # Waybar 模組設定 (工作區、時鐘、CPU/RAM、Wi-Fi、藍牙、電量)
│   ├── style.css               # Waybar 深紫配色樣式
│   └── scripts/
│       ├── bt-tui.py           # 輕量賽博紫藍牙管理 TUI (bluetoothctl)
│       ├── charge-high.sh      # 充電高於 90% 提示腳本
│       └── panel-toggle.sh     # 浮動 Wi-Fi / 藍牙面板與開關切換腳本
└── README.md
```

## 外觀與特色

### Kitty (`kitty/kitty.conf`)
- **字體**：`Maple Mono NF TC`（`12.0` pt）
- **純霧面深紫底色**：`background #171224`、`background_opacity 1.0`（不透明消光深紫，兼顧清晰閱讀）、`foreground #ede4ff`
- **高對比賽博紫調**：`#c77dff` 霓虹紫 / `#e0aaff` 薰衣草紫 / `#64dfdf` 電光青 / `#ff5c8a` 霓虹玫紅
- **細節設定**：`cursor_shape beam`、`window_padding_width 12`、`hide_window_decorations yes`、底部斜切 Powerline 分頁列

### Bash (`bash/.bashrc`)
- 支援 `TERM=xterm-kitty` 彩色提示字元
- `__cyber_prompt`：顯示紫羅蘭色 `user@host`、電光青路徑、薰衣草紫 Git 分支 `(branch)`，以及依上一指令回傳狀態變色的 `❯`（成功 `#c77dff` / 失敗 `#ff5c8a`）
- 保留針對 Intel/雙顯環境的 `sway` alias（`WLR_DRM_DEVICES` + `--unsupported-gpu`）

### Sway (`sway/config`)
- **視窗邊框與間距**：`default_border pixel 2`、`gaps inner 8`、`gaps outer 4`
- **紫色視窗邊框**：焦點視窗 `#c77dff`、非焦點 `#39294d` / `#251e38`、緊急通知 `#ff5c8a`
- **實用設定**：
  - 筆電觸控板手勢左右滑動切換工作區、自然捲動、點擊即點按 (`tap enabled`)
  - 闔上筆電上蓋自動執行 `swaylock -f -c 191522` 鎖屏
  - `$mod + Shift + s` 區域截圖並複製到剪貼簿（`slurp | grim -g - - | wl-copy`）
  - `$mod + n` 開啟／關閉置中浮動 Kitty Wi-Fi 選單 (`nmtui`)
  - `$mod + Shift + b` 開啟／關閉置中浮動 Kitty 藍牙管理 (`bt-tui.py`)
  - 桌布路徑：`~/Pictures/Wallpaper/lain.jpg`

### Waybar (`waybar/`)
- 頂部狀態列（高度 `30px`），深紫底 `#191522`、淺紫字 `#b9a8ce`、焦點工作區 `#39294d` / `#e4c5ff`
- 顯示 `sway/workspaces`、`sway/mode`、`clock`、`cpu`、`memory`、`network`、`bluetooth`、`battery`
- **Wi-Fi (`network`)**：追蹤 `wl*` 無線網卡；左鍵開啟／關閉浮動 `nmtui`、右鍵切換 Wi-Fi 開關
- **藍牙 (`bluetooth`)**：顯示已連線裝置與電量；左鍵開啟／關閉浮動 `bt-tui.py`（支援連線、斷線、配對、掃描、信任、移除、電源切換）、右鍵切換藍牙電源

### LibreWolf (`librewolf/`)
- **終端機設計與字體**：全域 UI、網址列、選單與分頁採用 `Maple Mono NF TC` 等寬字體與銳利圓角，網址列加上 `❯` 終端提示符
- **賽博紫毛玻璃**：沿用 Kitty / Waybar 同款色票（`#120e1c` / `#171224` / `#c77dff` / `#64dfdf` / `#ff5c8a`），工具列、網址列下拉清單、搜尋列與內部頁面卡片使用 `backdrop-filter: blur(...)` 毛玻璃效果
- **網站標籤置左**：透過 `sidebar.revamp` 與 `sidebar.verticalTabs` 開啟原生左側垂直分頁，選中分頁帶有左側霓虹紫發光指示條
- **內部頁面同步**：`userContent.css` 套用至 `about:home`、`about:newtab`、`about:privatebrowsing`、`about:config`、`about:preferences`、`about:addons`

## 相依套件參考

- `sway`、`waybar`、`swaylock`、`kitty`
- 網路與藍牙：`network-manager`（`nmcli` / `nmtui`）、`bluez`（`bluetoothctl`）、`python3`
- 截圖與剪貼簿：`slurp`、`grim`、`wl-clipboard`
- 程式啟動器：`wmenu`（`dmenu_path | wmenu`）或 `wofi`
- 字體：`Maple Mono NF TC`

## 套用與同步方式

### 還原設定到本機
```bash
mkdir -p ~/.config/kitty ~/.config/sway ~/.config/waybar/scripts

cp kitty/kitty.conf ~/.config/kitty/kitty.conf
cp sway/config ~/.config/sway/config
cp waybar/config ~/.config/waybar/config
cp waybar/style.css ~/.config/waybar/style.css
cp waybar/scripts/* ~/.config/waybar/scripts/
chmod +x ~/.config/waybar/scripts/*
cp bash/.bashrc ~/.bashrc

# 還原 LibreWolf 設定到目前的 *.default-release profile（需重啟 LibreWolf）
LW_PROFILE=$(find ~/.config/librewolf/librewolf ~/.librewolf -maxdepth 1 -type d -name '*.default-release' 2>/dev/null | head -n 1)
if [ -n "$LW_PROFILE" ]; then
  mkdir -p "$LW_PROFILE/chrome"
  cp librewolf/user.js "$LW_PROFILE/user.js"
  cp librewolf/chrome/* "$LW_PROFILE/chrome/"
fi
```

### 即時重新載入
```bash
swaymsg reload          # 重新載入 Sway
pkill -USR1 -x kitty    # 重新載入執行中的 Kitty
source ~/.bashrc        # 重新載入目前終端機的 Bash 設定
```
