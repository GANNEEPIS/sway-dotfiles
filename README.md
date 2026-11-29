# sway-dotfiles

Ubuntu 24.04 (Wayland) 下的 **Sway + Kitty + Waybar + Bash** 個人桌面設定備份，整體採用**霧面深紫 × 高對比賽博紫（Matte Cyber-Purple）**配色。

## 目錄結構

```text
sway-dotfiles/
├── bash/
│   └── .bashrc                 # Bash 設定與賽博紫提示字元 (__cyber_prompt)
├── kitty/
│   └── kitty.conf              # Kitty 終端機外觀、Maple Mono NF TC 字體與紫色主題
├── sway/
│   └── config                  # Sway 視窗管理、快捷鍵、觸控板手勢、紫框與間距
├── waybar/
│   ├── config                  # Waybar 模組設定 (工作區、時鐘、CPU/RAM、藍牙、電量)
│   ├── style.css               # Waybar 深紫配色樣式
│   └── scripts/
│       └── charge-high.sh      # 充電高於 90% 提示腳本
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
  - 桌布路徑：`~/Pictures/Wallpaper/lain.jpg`

### Waybar (`waybar/`)
- 頂部狀態列（高度 `30px`），深紫底 `#191522`、淺紫字 `#b9a8ce`、焦點工作區 `#39294d` / `#e4c5ff`
- 顯示 `sway/workspaces`、`sway/mode`、`clock`、`cpu`、`memory`、`bluetooth`、`battery`

## 相依套件參考

- `sway`、`waybar`、`swaylock`、`kitty`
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
cp waybar/scripts/charge-high.sh ~/.config/waybar/scripts/charge-high.sh
chmod +x ~/.config/waybar/scripts/charge-high.sh
cp bash/.bashrc ~/.bashrc
```

### 即時重新載入
```bash
swaymsg reload          # 重新載入 Sway
pkill -USR1 -x kitty    # 重新載入執行中的 Kitty
source ~/.bashrc        # 重新載入目前終端機的 Bash 設定
```
