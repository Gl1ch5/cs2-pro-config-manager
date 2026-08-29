<div align="center">

# CS2 Pro Config Manager & Sync
### Windows 11 Native Web UI • High-Speed CS2 Engine Synchronizer

![Windows 11](https://img.shields.io/badge/Windows-11%20Fluent%20Design-0078d4?style=for-the-badge&logo=windows11&logoColor=white)
![Python](https://img.shields.io/badge/Python-3.10%2B-3776ab?style=for-the-badge&logo=python&logoColor=white)
![Edge WebView2](https://img.shields.io/badge/Engine-Microsoft%20Edge%20WebView2-0078d4?style=for-the-badge&logo=microsoftedge&logoColor=white)
![CS2](https://img.shields.io/badge/Game-Counter--Strike%202-f59e0b?style=for-the-badge&logo=steam&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-22c55e?style=for-the-badge)

<br/>

<!-- Hero Infographics in Windows 11 Fluent Style -->
<img src="docs/infographics.svg" width="100%" alt="CS2 Config Pro Infographics" style="border-radius: 12px; box-shadow: 0 16px 40px rgba(0,0,0,0.6);" />

<br/><br/>

[English Documentation](#-english-documentation) • [Русскоязычная Документация](#-русскоязычная-документация)

</div>

---

<br/>

## 🌐 English Documentation

**CS2 Pro Config Manager** is an ultra-fast, lightweight desktop application designed for **Counter-Strike 2** with native **Windows 11 Fluent Design (WinUI 3)**. It allows players to instantly sync, test, preview, and selectively install configurations from over **890+ CS2 professional players** (such as *m0NESY, donk, s1mple, ZywOo, NiKo, ropz*) without overwriting their own essential keybinds, audio settings, or muscle memory.

### 📸 Application Interface

<div align="center">
  <img src="docs/screenshots/screenshot_dashboard.png" width="95%" alt="Dashboard Preview" style="border-radius: 10px; box-shadow: 0 12px 36px rgba(0,0,0,0.5);" />
</div>

### ⚡ Key Features

* **Real-time In-Game Crosshair & ViewModel Preview**: Pixel-accurate crosshair generator rendered over a real CS2 map scene based on actual game engine formulas.
* **Dual-Sync Userdata Injection**: Writes to `autoexec.cfg` and directly updates Steam Userdata `cs2_user_convars_0_slot0.vcfg` for instant 100% in-game application.
* **1-Click Sensitivity Slot**: Dedicated slot on the dashboard to test or apply mouse sensitivity in 1 click without affecting other cvars.
* **Ninja Backup & 1-Click Restore**: Automatically saves timestamped snapshots before any change. Click *"Вернуть свой конфиг"* to instantly rollback to your original settings.
* **Smart Filtered Diff Engine**: Compares your config with any pro player side-by-side, filtering out internal engine debug variables and neatly sorting by category (*Crosshair, ViewModel, Sens, Binds, HUD*).
* **Multi-threaded Parallel Path Discovery**: Scans all physical drives in parallel for Steam libraries and CS2 installation in milliseconds.
* **Windows 11 WinUI 3 Design**: Built with Microsoft Edge WebView2, Mica Dark glassmorphism, Segoe Fluent vector icons (no emojis), and zero-lag pointer capture dragging.

---

## 🇷🇺 Русскоязычная Документация

**CS2 Pro Config Manager** — легковесное и высокоскоростное приложение для **Counter-Strike 2**, созданное в стилистике **Windows 11 Fluent Design (WinUI 3)**. Позволяет мгновенно примерять, сравнивать и выборочно устанавливать конфиги более чем **890+ профессиональных игроков** (*m0NESY, donk, s1mple, ZywOo, NiKo, ropz*) без риска затереть свои бинды или звук.

### 🌟 Основные возможности

1. **Интерактивный предпросмотр прицела на фоне карты CS2**:
   - Отрисовка точного крестика с учетом зазора, толщины, длины, альфа-канала и цвета прямо на фоне реальной игровой сцены.
   - Код прицела CS2 (с функцией копирования в 1 клик).
2. **Dual-Sync Инъекция в память игры**:
   - Обновляет `autoexec.cfg` и напрямую синхронизирует convars в Steam Userdata `cs2_user_convars_0_slot0.vcfg`.
3. **Выделенный слот чувствительности**:
   - Возможность в 1 клик применить нужную сенсу без перезаписи всего конфига.
4. **Ниндзя-Бэкап и кнопка «Вернуть свой конфиг»**:
   - Полная защита ваших настроек. В любой момент можно вернуть свой оригинальный конфиг в 1 клик.
5. **Умное сравнение параметров (Smart Diff)**:
   - Наглядная таблица различий между вашим конфигом и игроком без отладочного мусора.
6. **Многопоточный поиск CS2**:
   - Параллельное сканирование всех дисков и Steam Userdata за миллисекунды.

---

### 🚀 Быстрый запуск

#### Запуск из исходного кода:
```bash
# 1. Клонировать репозиторий
git clone https://github.com/Gl1ch5/cs2-pro-config-manager.git
cd cs2-pro-config-manager

# 2. Запустить через батник
start.bat
```

---

<div align="center">
  <sub>Developed with ❤️ for the CS2 competitive community. Windows 11 Fluent Design System.</sub>
</div>
